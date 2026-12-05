"""The cookbook recipes in examples/ run end to end against the SDK's own mock
(astrada.testing.MockAstrada), with bodies from the recorded real responses in test/recorded where
one exists. Each test checks the calls a recipe makes, in order, and what it returns. Nothing goes
to an Astrada host. Every examples/*.py needs tests here, and they pass mypy --strict.

The TypeScript and Java SDKs have the same recipes under the same names, with the same calls in
the same order.
"""

import base64
import copy
import importlib.util
import json
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import ModuleType
from typing import Any, Dict, Iterator, List, Optional
from urllib.parse import parse_qs, urlsplit

import pytest

import astrada
from astrada.testing import MockAstrada, MockCall

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
RECORDED = Path(__file__).resolve().parent / "recorded"

SUBACCOUNT = "00000000-0000-4000-8000-0000000000a1"
OTHER_SUBACCOUNT = "00000000-0000-4000-8000-0000000000a2"
# A made-up test secret (the one the SDK's other tests use).
SECRET = "whsec_" + base64.b64encode(b"standin webhook secret, 32 bytes").decode()

TESTED = set()


def recipe(file: str):
    TESTED.add(file)
    return lambda fn: fn


def load(file: str) -> ModuleType:
    name = "cookbook_" + file[:-3].replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, EXAMPLES / file)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    return module


def recorded(name: str) -> Any:
    return copy.deepcopy(json.loads((RECORDED / name).read_text(encoding="utf-8"))["body"])


def operations(mock: MockAstrada) -> List[Optional[str]]:
    return [call.operation for call in mock.calls]


def query(call: MockCall, name: str) -> Optional[str]:
    values = call.query.get(name)
    return values[0] if values else None


@pytest.fixture
def mock() -> Iterator[MockAstrada]:
    with MockAstrada() as m:
        yield m


@pytest.fixture(scope="module")
def r1() -> ModuleType:
    return load("01-receive-webhooks.py")


@pytest.fixture(scope="module")
def r2() -> ModuleType:
    return load("02-register-webhook-per-subaccount.py")


@pytest.fixture(scope="module")
def r3() -> ModuleType:
    return load("03-subaccount-per-customer.py")


@pytest.fixture(scope="module")
def r4() -> ModuleType:
    return load("04-browser-token-for-enrollment.py")


@pytest.fixture(scope="module")
def r5() -> ModuleType:
    return load("05-list-cards-with-state.py")


@pytest.fixture(scope="module")
def r6() -> ModuleType:
    return load("06-transactions-and-messages.py")


def test_every_recipe_has_tests_here() -> None:
    files = sorted(p.name for p in EXAMPLES.glob("*.py"))
    assert len(files) >= 6
    assert files == sorted(TESTED), "a recipe without a test, or a test without a recipe"


def test_recipes_pass_mypy_strict() -> None:
    with tempfile.TemporaryDirectory() as work:
        config = Path(work) / "mypy.ini"
        config.write_text("[mypy]\nstrict = True\nplugins = pydantic.mypy\n"
                          "[mypy-astrada.*]\nfollow_imports = silent\n")
        result = subprocess.run(
            [sys.executable, "-m", "mypy", "--config-file", str(config), "--no-incremental",
             "--cache-dir", str(Path(work) / "cache"), *sorted(str(p) for p in EXAMPLES.glob("*.py"))],
            cwd=ROOT, text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr


# ---------------------------------------------------------------------------------------------
# R1: receive webhooks

R1 = recipe("01-receive-webhooks.py")


class ReceiverStores:
    def __init__(self, secrets: Optional[Dict[str, str]] = None) -> None:
        self.secrets = {SUBACCOUNT: SECRET} if secrets is None else secrets
        self.seen_ids: set = set()
        self.queued: list = []
        self.kept: list = []
        self.steps: list = []
        self.queue_down = False
        self.crash_before_recording = False

    def secret_for(self, subaccount_id: str) -> Optional[str]:
        return self.secrets.get(subaccount_id)

    def seen(self, delivery_id: str) -> bool:
        return delivery_id in self.seen_ids

    def remember(self, delivery_id: str) -> None:
        if self.crash_before_recording:
            raise RuntimeError("crashed before recording")
        self.steps.append("remember " + delivery_id)
        self.seen_ids.add(delivery_id)

    def enqueue(self, job: Any) -> None:
        if self.queue_down:
            raise RuntimeError("queue down")
        self.steps.append("enqueue " + job.event.id)
        self.queued.append(job)

    def keep(self, kept: Any) -> None:
        self.kept.append(kept)


def transaction_body(**changes: Any) -> bytes:
    """The recorded transaction, as a transaction.created body."""
    transaction = recorded("GET_transactions_id.200.json")
    transaction.pop("_embedded", None)
    transaction.update(changes)
    return json.dumps(transaction).encode()


@R1
def test_r1_verifies_queues_once_and_the_worker_keeps_the_newest(r1: ModuleType, mock: MockAstrada) -> None:
    stores = ReceiverStores()
    body = transaction_body()
    headers = astrada.sign_test_webhook(SECRET, body, event_type="transaction.created", msg_id="msg_first")

    assert r1.receive_delivery(stores, SUBACCOUNT, body, headers) == 204
    # The same delivery again (a retry keeps its id): answered, not queued twice.
    assert r1.receive_delivery(stores, SUBACCOUNT, body, headers) == 204
    assert len(stores.queued) == 1
    assert stores.queued[0].subaccount_id == SUBACCOUNT
    assert stores.queued[0].event.id == "msg_first"
    assert stores.queued[0].event.type == "transaction.created"

    # The work runs after the answer: the worker stores the transaction...
    table: Dict[str, Dict[str, Any]] = {}
    r1.work(stores.queued[0], table)
    transaction_id = json.loads(body)["id"]
    assert table[transaction_id]["status"] == "PENDING"
    assert table[transaction_id]["amount"] == 12.34
    assert table[transaction_id]["currency"] == "USD"
    # ...a newer update replaces it, and an older one arriving late does not.
    newer = transaction_body(status="SETTLED", updatedAt="2026-11-29T10:00:00.000Z")
    r1.receive_delivery(stores, SUBACCOUNT, newer,
                        astrada.sign_test_webhook(SECRET, newer, event_type="transaction.updated"))
    r1.work(stores.queued[1], table)
    r1.work(stores.queued[0], table)
    assert table[transaction_id]["status"] == "SETTLED"
    # Receiving makes no API call.
    assert mock.calls == []


@R1
def test_r1_400_for_changed_body_wrong_secret_or_stale_timestamp(r1: ModuleType) -> None:
    stores = ReceiverStores()
    body = transaction_body()
    headers = astrada.sign_test_webhook(SECRET, body, event_type="transaction.created")
    one_byte_changed = body.replace(b'"PENDING"', b'"PENDINH"')
    assert r1.receive_delivery(stores, SUBACCOUNT, one_byte_changed, headers) == 400
    other = "whsec_" + base64.b64encode(b"another made-up secret, 32 bytes").decode()
    assert r1.receive_delivery(
        stores, SUBACCOUNT, body, astrada.sign_test_webhook(other, body, event_type="transaction.created")) == 400
    stale = astrada.sign_test_webhook(SECRET, body, event_type="transaction.created",
                                      timestamp=int(time.time()) - 6 * 60)
    assert r1.receive_delivery(stores, SUBACCOUNT, body, stale) == 400
    assert stores.queued == [] and stores.kept == []


@R1
def test_r1_a_signed_body_that_does_not_fit_its_type_is_kept_and_answered_204(r1: ModuleType) -> None:
    stores = ReceiverStores()
    body = transaction_body()
    # A transaction body sent under the transaction message type.
    mismatched = astrada.sign_test_webhook(SECRET, body, event_type="transactionmessage.created",
                                           msg_id="msg_mismatch")
    assert r1.receive_delivery(stores, SUBACCOUNT, body, mismatched) == 204
    # A transaction body this SDK cannot read (status is not a string).
    unreadable = transaction_body(status=7)
    assert r1.receive_delivery(
        stores, SUBACCOUNT, unreadable,
        astrada.sign_test_webhook(SECRET, unreadable, event_type="transaction.created")) == 204
    assert stores.queued == []
    assert len(stores.kept) == 2
    assert stores.kept[0].body == body
    assert stores.kept[0].headers["webhook-id"] == "msg_mismatch"
    assert "unreadable at status" in stores.kept[1].reason


@R1
def test_r1_signed_body_that_is_not_json_is_kept_and_answered_204(r1: ModuleType) -> None:
    # As in the TypeScript recipe: WebhookNotJsonError (since 3.0.3) is caught before
    # WebhookVerificationError, kept, and answered 204. Nothing is queued.
    stores = ReceiverStores()
    assert r1.receive_delivery(
        stores, SUBACCOUNT, b"not json",
        astrada.sign_test_webhook(SECRET, b"not json", event_type="transaction.created")) == 204
    assert len(stores.kept) == 1
    assert stores.kept[0].body == b"not json"
    assert "not JSON" in stores.kept[0].reason
    assert stores.queued == []


@R1
def test_r1_queue_first_then_record_so_a_crash_cannot_lose_an_event(r1: ModuleType) -> None:
    stores = ReceiverStores()
    body = transaction_body()
    headers = astrada.sign_test_webhook(SECRET, body, event_type="transaction.created", msg_id="msg_retry")
    assert r1.receive_delivery(stores, OTHER_SUBACCOUNT, body, headers) == 404
    # The queue is down: nothing is recorded, so the retry is queued.
    stores.queue_down = True
    with pytest.raises(RuntimeError, match="queue down"):
        r1.receive_delivery(stores, SUBACCOUNT, body, headers)
    assert stores.steps == []
    stores.queue_down = False
    # A crash between the two steps (recording fails after the job is queued). The retry is
    # queued again: a duplicate job, never a lost one.
    stores.crash_before_recording = True
    with pytest.raises(RuntimeError, match="crashed"):
        r1.receive_delivery(stores, SUBACCOUNT, body, headers)
    stores.crash_before_recording = False
    assert r1.receive_delivery(stores, SUBACCOUNT, body, headers) == 204
    assert stores.steps == ["enqueue msg_retry", "enqueue msg_retry", "remember msg_retry"]
    # Recorded now: a further retry is answered and not queued.
    assert r1.receive_delivery(stores, SUBACCOUNT, body, headers) == 204
    assert len(stores.queued) == 2


def serve(handler: Any) -> Any:
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def http(method: str, url: str, body: Optional[bytes] = None, headers: Optional[Dict[str, str]] = None) -> Any:
    request = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(request) as answer:
            return answer.status, dict(answer.headers), answer.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read().decode()


def raw_post(port: int, path: str, headers: Dict[str, str], content_length: str) -> Any:
    """Sends only the request line and headers (no body), with the Content-Length given. Returns
    the status and whether the server closed the connection after answering."""
    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
        lines = ["POST %s HTTP/1.1" % path, "Host: 127.0.0.1", "Content-Length: " + content_length]
        lines += ["%s: %s" % (name, value) for name, value in headers.items()]
        sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        received = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            received += chunk
    status_line = received.split(b"\r\n", 1)[0].decode()
    return int(status_line.split()[1]), True


@R1
def test_r1_the_http_endpoint(r1: ModuleType) -> None:
    stores = ReceiverStores()
    server = serve(r1.webhook_endpoint(stores))
    base = "http://127.0.0.1:%d" % server.server_address[1]
    try:
        body = transaction_body()
        headers = astrada.sign_test_webhook(SECRET, body, event_type="transaction.created")
        path = "/astrada/webhooks/" + SUBACCOUNT
        assert http("POST", base + path, body, headers)[0] == 204
        assert http("POST", base + path, body + b" ", headers)[0] == 400
        assert http("POST", base + "/somewhere/else", body, headers)[0] == 404
        # A body over the cap is refused before it is read (the status comes back with no body
        # sent at all); a Content-Length that is negative or not a number is 400. Nothing queued.
        port = server.server_address[1]
        assert raw_post(port, path, headers, str(r1.MAX_BODY_BYTES + 1)) == (413, True)
        assert raw_post(port, path, headers, "-1") == (400, True)
        assert raw_post(port, path, headers, "twelve") == (400, True)
        assert len(stores.queued) == 1
        stores.queue_down = True
        fresh = astrada.sign_test_webhook(SECRET, body, event_type="transaction.created")
        assert http("POST", base + path, body, fresh)[0] == 500
        assert len(stores.queued) == 1
    finally:
        server.shutdown()
        server.server_close()


# ---------------------------------------------------------------------------------------------
# R2: one webhook per subaccount

R2 = recipe("02-register-webhook-per-subaccount.py")
RECEIVER = "https://hooks.northwind.example"


class Registrations:
    def __init__(self, initial: Optional[Dict[str, Any]] = None) -> None:
        self.saved: Dict[str, Any] = dict(initial or {})

    def get(self, subaccount_id: str) -> Any:
        return self.saved.get(subaccount_id)

    def save(self, subaccount_id: str, registration: Any) -> None:
        self.saved[subaccount_id] = registration


def webhook(**fields: Any) -> Dict[str, Any]:
    """A webhook as GET /webhooks lists it (the recorded one, with these fields)."""
    base = recorded("GET_webhooks.200.json")["_embedded"]["items"][0]
    base.update({"subaccountId": SUBACCOUNT, "_links": {"self": {"href": "/webhooks/" + fields["id"]}}})
    base.update(fields)
    return base


def page(key: str, items: List[Any], next_href: Optional[str] = None) -> Dict[str, Any]:
    links: Dict[str, Any] = {"self": {"href": "/" + key}}
    if next_href:
        links["next"] = {"href": next_href}
    return {"_embedded": {key: items}, "_links": links}


WH_STRAY = "00000000-0000-4000-8000-0000000000b1"
WH_OTHER = "00000000-0000-4000-8000-0000000000b2"
WH_NEW = "00000000-0000-4000-8000-0000000000b3"
WH_KEPT = "00000000-0000-4000-8000-0000000000b4"


@R2
def test_r2_first_run(r2: ModuleType, mock: MockAstrada) -> None:
    url = r2.webhook_url_for(RECEIVER + "/", SUBACCOUNT)
    assert url == RECEIVER + "/astrada/webhooks/" + SUBACCOUNT
    stray = webhook(id=WH_STRAY, url=url, eventTypes=["transaction.created"])
    elsewhere = webhook(id=WH_OTHER, url="https://other.northwind.example/hook")
    mock.respond("list_webhooks", handler=lambda call: (200, {"_embedded": {"items": [stray]}, "_links": {"self": {"href": "/webhooks"}}})
                 if query(call, "cursor") == "page2" else
                 (200, {"_embedded": {"items": [elsewhere]}, "_links": {"self": {"href": "/webhooks"}, "next": {"href": "/webhooks?subaccountId=%s&cursor=page2" % SUBACCOUNT}}}))
    mock.respond("create_webhook", handler=lambda call: (201, {**recorded("POST_webhooks.201.json"), **call.body, "id": WH_NEW, "secret": "whsec_made-up-for-the-test"}))
    mock.respond("delete_webhook", status=204)
    registrations = Registrations()

    result = r2.ensure_webhook(mock.client, registrations, SUBACCOUNT, RECEIVER)

    assert operations(mock) == ["list_webhooks", "list_webhooks", "create_webhook", "delete_webhook"]
    assert query(mock.calls[0], "subaccountId") == SUBACCOUNT
    assert query(mock.calls[1], "subaccountId") == SUBACCOUNT
    assert mock.calls[2].body == {"url": url, "subaccountId": SUBACCOUNT, "eventTypes": r2.EVENT_TYPES,
                                  "enabled": True, "description": "Northwind Travel receiver"}
    assert mock.calls[3].path == "/webhooks/" + WH_STRAY
    assert result == r2.EnsureWebhookResult(WH_NEW, True, False, [WH_STRAY])
    assert registrations.saved[SUBACCOUNT] == r2.Registration(WH_NEW, "whsec_made-up-for-the-test")


@R2
def test_r2_rerun_changes_nothing_and_drifted_types_are_updated(r2: ModuleType) -> None:
    url = r2.webhook_url_for(RECEIVER, SUBACCOUNT)
    held = r2.Registration(WH_KEPT, "whsec_made-up-for-the-test")
    with MockAstrada() as same:
        same.respond("list_webhooks", body=page("items", [webhook(id=WH_KEPT, url=url, eventTypes=list(reversed(r2.EVENT_TYPES)))]))
        unchanged = r2.ensure_webhook(same.client, Registrations({SUBACCOUNT: held}), SUBACCOUNT, RECEIVER)
        assert operations(same) == ["list_webhooks"]
        assert unchanged == r2.EnsureWebhookResult(WH_KEPT, False, False, [])
    with MockAstrada() as drifted:
        drifted.respond("list_webhooks", body=page("items", [webhook(id=WH_KEPT, url=url, eventTypes=["transaction.created"])]))
        drifted.respond("update_webhook", handler=lambda call: (200, {**webhook(id=WH_KEPT, url=url), **call.body}))
        updated = r2.ensure_webhook(drifted.client, Registrations({SUBACCOUNT: held}), SUBACCOUNT, RECEIVER)
        assert operations(drifted) == ["list_webhooks", "update_webhook"]
        assert drifted.calls[1].path == "/webhooks/" + WH_KEPT
        assert drifted.calls[1].body == {"eventTypes": r2.EVENT_TYPES}
        assert updated.updated is True


@R2
def test_r2_demo_secrets_file_is_owner_only_even_when_it_was_there_before(
        r2: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    import stat
    monkeypatch.chdir(tmp_path)
    Path(r2.DEMO_REGISTRATIONS_FILE).write_text("{}")
    os.chmod(r2.DEMO_REGISTRATIONS_FILE, 0o644)
    r2.DemoRegistrations().save(SUBACCOUNT, r2.Registration("00000000-0000-4000-8000-0000000000b1", "whsec_x"))
    assert stat.S_IMODE(os.stat(r2.DEMO_REGISTRATIONS_FILE).st_mode) == 0o600
    assert r2.DemoRegistrations().get(SUBACCOUNT).secret == "whsec_x"
    assert not Path(r2.DEMO_REGISTRATIONS_FILE + ".tmp").exists()


@R2
def test_r2_a_saved_secret_whose_webhook_is_gone(r2: ModuleType, mock: MockAstrada) -> None:
    mock.respond("list_webhooks", body=page("items", []))
    mock.respond("create_webhook", handler=lambda call: (201, {**recorded("POST_webhooks.201.json"), **call.body, "id": WH_NEW, "secret": "whsec_second-made-up"}))
    registrations = Registrations({SUBACCOUNT: r2.Registration("00000000-0000-4000-8000-0000000000b9", "whsec_old")})
    result = r2.ensure_webhook(mock.client, registrations, SUBACCOUNT, RECEIVER)
    assert operations(mock) == ["list_webhooks", "create_webhook"]
    assert result.created is True
    assert registrations.saved[SUBACCOUNT] == r2.Registration(WH_NEW, "whsec_second-made-up")


# ---------------------------------------------------------------------------------------------
# R3: one subaccount per customer

R3 = recipe("03-subaccount-per-customer.py")


def subaccount(subaccount_id: str, name: str) -> Dict[str, Any]:
    body = recorded("GET_subaccounts.200.json")["_embedded"]["subaccounts"][0]
    body.update({"id": subaccount_id, "name": name, "_links": {"self": {"href": "/subaccounts/" + subaccount_id}}})
    return body


class Directory:
    def __init__(self, initial: Optional[Dict[str, str]] = None) -> None:
        self.mapping = dict(initial or {})
        self.log: List[str] = []

    def subaccount_for(self, customer_reference: str) -> Optional[str]:
        return self.mapping.get(customer_reference)

    def save_subaccount(self, customer_reference: str, subaccount_id: str) -> None:
        self.log.append("save %s %s" % (customer_reference, subaccount_id))
        self.mapping[customer_reference] = subaccount_id


@R3
def test_r3_a_saved_customer_makes_no_call(r3: ModuleType, mock: MockAstrada) -> None:
    directory = Directory({"northwind-travel": SUBACCOUNT})
    assert r3.subaccount_for_customer(mock.client, directory, "northwind-travel") == SUBACCOUNT
    assert mock.calls == []


@R3
def test_r3_a_new_customer_is_created_prepared_then_saved(r3: ModuleType, mock: MockAstrada) -> None:
    mock.respond("list_subaccounts", handler=lambda call: (200, page("subaccounts", [subaccount(OTHER_SUBACCOUNT, "contoso-ltd")]))
                 if query(call, "cursor") == "next" else
                 (200, page("subaccounts", [subaccount("00000000-0000-4000-8000-0000000000a3", "fabrikam")], "/subaccounts?limit=50&cursor=next")))
    mock.respond("create_subaccount", handler=lambda call: (201, subaccount(SUBACCOUNT, call.body["name"])))
    directory = Directory()
    found = r3.subaccount_for_customer(mock.client, directory, "northwind-travel",
                                       lambda created: directory.log.append("prepare " + created))
    assert found == SUBACCOUNT
    assert operations(mock) == ["list_subaccounts", "list_subaccounts", "create_subaccount"]
    assert query(mock.calls[0], "limit") == "50"
    assert mock.calls[2].body == {"name": "northwind-travel", "configurations": {
        "VISA": {"countries": "*"}, "MASTERCARD": {"countries": "*"}}}
    # The webhook (prepare) comes before the save, so a saved subaccount always has one.
    assert directory.log == ["prepare " + SUBACCOUNT, "save northwind-travel " + SUBACCOUNT]


@R3
def test_r3_made_before_but_not_saved_is_found_by_name(r3: ModuleType, mock: MockAstrada) -> None:
    mock.respond("list_subaccounts", body=page("subaccounts", [subaccount(SUBACCOUNT, "northwind-travel")], "/subaccounts?cursor=more"))
    directory = Directory()
    assert r3.subaccount_for_customer(mock.client, directory, "northwind-travel",
                                      lambda created: directory.log.append("prepare " + created)) == SUBACCOUNT
    assert operations(mock) == ["list_subaccounts"]
    assert directory.log == ["prepare " + SUBACCOUNT, "save northwind-travel " + SUBACCOUNT]


# ---------------------------------------------------------------------------------------------
# R4: a browser token for one user's subaccount

R4 = recipe("04-browser-token-for-enrollment.py")


class LoginPool:
    """The mock's connection pool, with a login that names the client it was asked for and
    states its scopes."""

    def __init__(self, inner: Any, scopes: str) -> None:
        self.inner = inner
        self.scopes = scopes
        self.logins: List[str] = []

    def request(self, method: str, url: str, body: Any = None, fields: Any = None, **rest: Any) -> Any:
        if urlsplit(url).path.endswith("/protocol/openid-connect/token"):
            client_id = (fields or {}).get("client_id") or parse_qs(body or "").get("client_id", [""])[0]
            self.logins.append(client_id)
            from astrada.testing import _response
            return _response(200, {"access_token": "token-for-%s-%d" % (client_id, len(self.logins)),
                                    "token_type": "Bearer", "expires_in": 300, "scope": self.scopes})
        return self.inner.request(method, url, body=body, fields=fields, **rest)

    def clear(self) -> None:
        return None


def token_mock(scopes: str, environment: str = "sandbox") -> Any:
    mock = MockAstrada(astrada.Astrada("test-account", "backend-client", "backend-secret",
                                       environment=environment, retries=0))
    pool = LoginPool(mock.client.auth.pool_manager, scopes)
    mock.client.auth.pool_manager = pool
    return mock, pool


class Sessions:
    def user_of(self, request: Any) -> Optional[str]:
        return "ada" if request.headers.get("Cookie") == "session=ada" else None

    def owns(self, user_id: str, subaccount_id: str) -> bool:
        return user_id == "ada" and subaccount_id == SUBACCOUNT


def ask(base: str, subaccount_id: str, cookie: Optional[str] = None) -> Any:
    return http("GET", "%s/your-backend/astrada-sdk-token?subaccountId=%s" % (base, subaccount_id),
                headers={"Cookie": cookie} if cookie else {})


@R4
def test_r4_only_a_signed_in_owner_gets_a_token_minted_with_the_sdk_client(r4: ModuleType) -> None:
    mock, pool = token_mock(" ".join(r4.ALLOWED_SCOPES))
    sdk_client = r4.SdkClient("sdk-client", "sdk-secret", r4.ALLOWED_SCOPES)
    server = serve(r4.sdk_token_route(mock.client, sdk_client, Sessions()))
    base = "http://127.0.0.1:%d" % server.server_address[1]
    try:
        assert ask(base, SUBACCOUNT)[0] == 401  # not signed in
        assert ask(base, OTHER_SUBACCOUNT, "session=ada")[0] == 403  # not hers
        assert pool.logins == [], "no token is minted for a refused caller"
        status, headers, text = ask(base, SUBACCOUNT, "session=ada")
        assert status == 200
        assert headers["Cache-Control"] == "no-store"
        assert headers["Content-Type"].startswith("text/plain")
        assert text == "token-for-sdk-client-1"
        assert ask(base, SUBACCOUNT, "session=ada")[2] == "token-for-sdk-client-2"
    finally:
        server.shutdown()
        server.server_close()
    # Two logins, both as the SDK client; the backend client never logged in, so its token never left.
    assert pool.logins == ["sdk-client", "sdk-client"]
    assert mock.calls == []


@R4
def test_r4_an_sdk_client_with_an_extra_scope_gets_502_and_no_token(r4: ModuleType, capsys: Any) -> None:
    mock, pool = token_mock(" ".join([*r4.ALLOWED_SCOPES, "banking:admin"]))
    sdk_client = r4.SdkClient("sdk-client", "sdk-secret", r4.ALLOWED_SCOPES)
    server = serve(r4.sdk_token_route(mock.client, sdk_client, Sessions()))
    try:
        status, _, text = ask("http://127.0.0.1:%d" % server.server_address[1], SUBACCOUNT, "session=ada")
    finally:
        server.shutdown()
        server.server_close()
    assert (status, text) == (502, "")
    assert pool.logins == ["sdk-client"]
    assert "banking:admin" in capsys.readouterr().out


@R4
def test_r4_the_backend_client_in_production_is_502_before_any_login(r4: ModuleType) -> None:
    mock, pool = token_mock(" ".join(r4.ALLOWED_SCOPES), environment="production")
    wrong = r4.SdkClient("backend-client", "backend-secret", r4.ALLOWED_SCOPES)
    server = serve(r4.sdk_token_route(mock.client, wrong, Sessions()))
    try:
        assert ask("http://127.0.0.1:%d" % server.server_address[1], SUBACCOUNT, "session=ada")[0] == 502
    finally:
        server.shutdown()
        server.server_close()
    assert pool.logins == []


@R4
def test_r4_allowed_scopes_for(r4: ModuleType) -> None:
    assert r4.allowed_scopes_for("sandbox", True) is None
    assert r4.allowed_scopes_for("sandbox", False) == r4.ALLOWED_SCOPES
    assert r4.allowed_scopes_for("production", True) == r4.ALLOWED_SCOPES
    assert "banking:admin" not in r4.ALLOWED_SCOPES and "webhooks:write" not in r4.ALLOWED_SCOPES


# ---------------------------------------------------------------------------------------------
# R5: cards with their state

R5 = recipe("05-list-cards-with-state.py")

CARD_A = "00000000-0000-4000-8000-00000000aaaa"
CARD_B = "00000000-0000-4000-8000-00000000bbbb"
CARD_C = "00000000-0000-4000-8000-00000000cccc"


@R5
def test_r5_one_row_per_card(r5: ModuleType, mock: MockAstrada) -> None:
    base = recorded("GET_card-subscriptions.200.json")["_embedded"]["cardSubscriptions"][0]
    card = recorded("GET_cards_id.200.json")

    def sub(sub_id: str, card_id: str, state: str, created_at: str, with_card: bool = True) -> Dict[str, Any]:
        body = {**copy.deepcopy(base), "id": sub_id, "cardId": card_id, "state": state,
                "createdAt": created_at, "subaccountId": SUBACCOUNT}
        if with_card:
            body["_embedded"] = {"card": {**card, "id": card_id, "last4digits": card_id[-4:],
                                          "expiryMonth": 3, "expiryYear": 2029}}
        return body

    s = lambda n: "00000000-0000-4000-8000-0000000000c%d" % n  # noqa: E731
    # Card A: re-enrolled; the active subscription is older than the deactivated one.
    # Card B: no active one; the newest wins. Card C: pending, and its card was not embedded.
    page1 = [sub(s(1), CARD_A, "deactivated", "2026-11-20T00:00:00.000Z"),
             sub(s(2), CARD_B, "expired", "2026-01-01T00:00:00.000Z")]
    page2 = [sub(s(3), CARD_A, "active", "2026-10-01T00:00:00.000Z"),
             sub(s(4), CARD_B, "deactivated", "2026-06-01T00:00:00.000Z"),
             sub(s(5), CARD_C, "pending", "2026-11-01T00:00:00.000Z", False)]
    mock.respond("list_card_subscriptions", handler=lambda call: (200, page("cardSubscriptions", page2))
                 if query(call, "offset") == "2" else
                 (200, page("cardSubscriptions", page1, "/card-subscriptions?subaccountId=%s&expand=card&limit=100&offset=2" % SUBACCOUNT)))

    rows = r5.cards_with_state(mock.client, SUBACCOUNT)

    assert operations(mock) == ["list_card_subscriptions", "list_card_subscriptions"]
    assert query(mock.calls[0], "subaccountId") == SUBACCOUNT
    assert query(mock.calls[0], "expand") == "card"
    assert query(mock.calls[0], "limit") == "100"
    assert query(mock.calls[1], "offset") == "2"
    by_card = {row.card_id: row for row in rows}
    assert len(rows) == 3
    assert by_card[CARD_A] == r5.CardRow(CARD_A, "aaaa", "mastercard", "03/2029", "active", s(3),
                                         "2026-10-01T00:00:00+00:00")
    assert (by_card[CARD_B].subscription_id, by_card[CARD_B].state) == (s(4), "deactivated")
    assert by_card[CARD_C].state == "pending"
    assert by_card[CARD_C].last4 is None


# ---------------------------------------------------------------------------------------------
# R6: transactions and their messages

R6 = recipe("06-transactions-and-messages.py")

M_AUTH = "00000000-0000-4000-8000-0000000000d1"
M_CLEAR = "00000000-0000-4000-8000-0000000000d2"
M_OTHER = "00000000-0000-4000-8000-0000000000d3"
T1, T2, T3 = ("00000000-0000-4000-8000-0000000000e%d" % n for n in (1, 2, 3))
RECORDED_AT = {M_AUTH: "2026-11-28T03:26:10.145Z", M_CLEAR: "2026-11-29T05:00:00.000Z",
               M_OTHER: "2026-11-27T01:00:00.000Z"}


def transaction(transaction_id: str, message_ids: List[str]) -> Dict[str, Any]:
    body = recorded("GET_transactions_id.200.json")
    body.pop("_embedded", None)
    # The first link as a bare path: the API has sent links that way (test/recorded, message self).
    body["_links"]["messages"] = ["/transaction-messages/" + m if i == 0 else {"href": "/transaction-messages/" + m}
                                  for i, m in enumerate(message_ids)]
    body.update({"id": transaction_id, "subaccountId": SUBACCOUNT})
    return body


def transactions_mock() -> MockAstrada:
    mock = MockAstrada()
    mock.respond("list_transactions", handler=lambda call: (200, page("transactions", [transaction(T3, [M_OTHER])]))
                 if query(call, "cursor") == "c2" else
                 (200, page("transactions", [transaction(T1, [M_CLEAR, M_AUTH]), transaction(T2, [])],
                            "/transactions?subaccountId=%s&limit=50&cursor=c2" % SUBACCOUNT)))

    def message(call: MockCall) -> Any:
        message_id = call.path.rsplit("/", 1)[1]
        return 200, {**recorded("GET_transaction-messages_id.200.json"), "id": message_id,
                     "createdDateTime": RECORDED_AT[message_id],
                     "messageType": "FINL_ADVC" if message_id == M_CLEAR else "AUTH_REQU"}

    mock.respond("get_transaction_message", handler=message)
    return mock


@R6
def test_r6_every_page_and_each_transactions_messages_in_recorded_order(r6: ModuleType) -> None:
    with transactions_mock() as mock:
        seen = [(str(item.transaction.id), ["%s:%s" % (m.id, m.message_type) for m in item.messages])
                for item in r6.transactions_with_messages(mock.client, SUBACCOUNT)]
        assert seen == [(T1, [M_AUTH + ":AUTH_REQU", M_CLEAR + ":FINL_ADVC"]), (T2, []),
                        (T3, [M_OTHER + ":AUTH_REQU"])]
        # Pages are read as the loop reaches them.
        assert operations(mock) == ["list_transactions", "get_transaction_message", "get_transaction_message",
                                    "list_transactions", "get_transaction_message"]
        assert query(mock.calls[0], "subaccountId") == SUBACCOUNT
        assert query(mock.calls[0], "limit") == "50"
        assert query(mock.calls[0], "order") == "desc"  # newest first, as the header says
        assert [c.path.rsplit("/", 1)[1] for c in mock.calls if c.operation == "get_transaction_message"] == [
            M_CLEAR, M_AUTH, M_OTHER]
        assert query(mock.calls[3], "cursor") == "c2"


@R6
def test_r6_a_cap_stops_reading_pages(r6: ModuleType) -> None:
    with transactions_mock() as mock:
        ids = [str(item.transaction.id) for item in r6.transactions_with_messages(mock.client, SUBACCOUNT, 1)]
        assert ids == [T1]
        assert operations(mock) == ["list_transactions", "get_transaction_message", "get_transaction_message"]
    assert r6.message_id_of(astrada.Link(href="/transaction-messages/abc")) == "abc"
    assert r6.message_id_of(astrada.Link(href="https://api.example/transaction-messages/def?x=1")) == "def"
    with pytest.raises(ValueError, match="No message id"):
        r6.message_id_of(astrada.Link(href=""))


# ---------------------------------------------------------------------------------------------
# R14: submit a bulk feed, hear its state change, read its results

R14 = recipe("14-bulk-feed-submit-and-webhook.py")
FEED = "00000000-0000-4000-8000-0000000000f1"
FEED_PARAMS = {"network": "VISA", "type": "VCF", "networkReference": "1_123_45_6789", "subaccountId": SUBACCOUNT}


@pytest.fixture(scope="module")
def r14() -> ModuleType:
    return load("14-bulk-feed-submit-and-webhook.py")


@pytest.fixture(scope="module")
def r15() -> ModuleType:
    return load("15-spend-by-subaccount-and-card.py")


def feed_body(**fields: Any) -> Dict[str, Any]:
    body = {"_links": {"self": {"href": "/network-bulk-feeds/" + FEED}}, "id": FEED, "subaccountId": SUBACCOUNT,
            "network": "VISA", "networkReference": "1_123_45_6789", "state": "submitted", "type": "VCF",
            "panFormat": "encrypted", "createdAt": "2026-11-30T10:00:00.000Z", "updatedAt": "2026-11-30T10:00:00.000Z"}
    body.update(fields)
    return body


CONFLICT = {"title": "Conflict", "detail": "The network bulk feed already exists"}


@R14
def test_r14_submits_once_and_a_409_finds_the_existing_feed(r14: ModuleType) -> None:
    with MockAstrada() as fresh:
        fresh.respond("create_network_bulk_feed", handler=lambda call: (201, feed_body(**call.body)))
        feed, created = r14.submit_bulk_feed(fresh.client, FEED_PARAMS)
        assert (created, feed.state) == (True, "submitted")
        assert operations(fresh) == ["create_network_bulk_feed"]
        assert fresh.calls[0].body == FEED_PARAMS
    with MockAstrada() as again:
        again.respond("create_network_bulk_feed", status=409, body=CONFLICT)
        again.respond("list_network_bulk_feeds", body=page("networkBulkFeeds", [feed_body(state="active")]))
        feed, created = r14.submit_bulk_feed(again.client, FEED_PARAMS)
        assert (created, str(feed.id), feed.state) == (False, FEED, "active")
        assert operations(again) == ["create_network_bulk_feed", "list_network_bulk_feeds"]
        assert query(again.calls[1], "networkReference") == "1_123_45_6789"
        assert query(again.calls[1], "subaccountId") == SUBACCOUNT
    with MockAstrada() as elsewhere:
        elsewhere.respond("create_network_bulk_feed", status=409, body=CONFLICT)
        elsewhere.respond("list_network_bulk_feeds", body=page("networkBulkFeeds", []))
        with pytest.raises(astrada.ConflictError):
            r14.submit_bulk_feed(elsewhere.client, FEED_PARAMS)


@R14
def test_r14_sends_an_idempotency_key_and_raises_a_409_in_flight(r14: ModuleType) -> None:
    with MockAstrada() as fresh:
        fresh.respond("create_network_bulk_feed", handler=lambda call: (201, feed_body(**call.body)))
        r14.submit_bulk_feed(fresh.client, FEED_PARAMS)
        sent = {name.lower(): value for name, value in fresh.calls[0].headers.items()}
        assert sent.get("idempotency-key"), "the SDK sends a key with the create"
    in_flight = {"title": "Conflict", "detail": "A request with this Idempotency-Key is still in progress.",
                 "code": "IDEMPOTENCY_KEY_IN_FLIGHT"}
    with MockAstrada() as busy:
        busy.respond("create_network_bulk_feed", status=409, body=in_flight)
        with pytest.raises(astrada.IdempotencyKeyInFlightError) as raised:
            r14.submit_bulk_feed(busy.client, FEED_PARAMS)
        assert raised.value.code == "IDEMPOTENCY_KEY_IN_FLIGHT"
        assert operations(busy) == ["create_network_bulk_feed"]


@R14
def test_r14_recipe_1_receives_the_event_and_the_worker_step_reads_the_results(r1: ModuleType, r14: ModuleType, mock: MockAstrada) -> None:
    base = recorded("GET_card-subscriptions.200.json")["_embedded"]["cardSubscriptions"][0]

    def subs(states: List[str]) -> List[Dict[str, Any]]:
        return [{**copy.deepcopy(base), "id": "00000000-0000-4000-8000-00000000010%d" % i, "state": state,
                 "networkBulkFeedId": FEED, "enrollmentType": "network-bulk"} for i, state in enumerate(states)]

    mock.respond("get_network_bulk_feed", body=feed_body(state="active", updatedAt="2026-12-01T09:00:00.000Z"))
    mock.respond("list_card_subscriptions", handler=lambda call: (200, page("cardSubscriptions", subs(["pending"])))
                 if query(call, "offset") == "2" else
                 (200, page("cardSubscriptions", subs(["active", "active"]),
                            "/card-subscriptions?networkBulkFeedId=%s&limit=100&offset=2" % FEED)))
    stores = ReceiverStores()
    # The statechanged body, as the API reference's example has it (ids made up).
    body = json.dumps({"_links": {"self": {"href": "/network-bulk-feeds/" + FEED}}, "id": FEED,
                       "subaccountId": SUBACCOUNT, "network": "VISA", "networkReference": "1_123_45_6789",
                       "type": "VCF", "oldState": "submitted", "newState": "active",
                       "createdAt": "2026-11-30T10:00:00.000Z", "updatedAt": "2026-12-01T09:00:00.000Z"}).encode()
    headers = astrada.sign_test_webhook(SECRET, body, event_type="networkbulkfeed.statechanged", msg_id="msg_feed")
    assert r1.receive_delivery(stores, SUBACCOUNT, body, headers) == 204
    assert len(stores.queued) == 1
    assert mock.calls == [], "receiving makes no API call"

    reports: List[Any] = []
    results = r14.on_bulk_feed_event(mock.client, stores.queued[0], lambda r, change: reports.append((r, change)))
    assert results == r14.FeedResults(FEED, "active", "VCF", None, {"active": 2, "pending": 1})
    assert reports[0][1] == {"old_state": "submitted", "new_state": "active"}
    assert operations(mock) == ["get_network_bulk_feed", "list_card_subscriptions", "list_card_subscriptions"]
    assert mock.calls[0].path == "/network-bulk-feeds/" + FEED
    assert query(mock.calls[1], "networkBulkFeedId") == FEED
    assert query(mock.calls[1], "limit") == "100"

    # Another event type is not this step's: nothing read.
    other_event = copy.copy(stores.queued[0].event)
    other_event.type = "transaction.created"
    other = r1.WebhookJob(SUBACCOUNT, other_event)
    assert r14.on_bulk_feed_event(mock.client, other, lambda r, c: None) is None
    assert len(mock.calls) == 3


@R14
def test_r14_a_failed_visa_feed_reads_its_reason(r14: ModuleType, mock: MockAstrada) -> None:
    reason = "Starter data ingestion failed: invalid RPIC configuration"
    mock.respond("get_network_bulk_feed", body=feed_body(state="failed", type=None, errorReason=reason))
    mock.respond("list_card_subscriptions", body=page("cardSubscriptions", []))
    assert r14.read_feed_results(mock.client, FEED) == r14.FeedResults(FEED, "failed", None, reason, {})
    assert operations(mock) == ["get_network_bulk_feed", "list_card_subscriptions"]


# ---------------------------------------------------------------------------------------------
# R15: spend by subaccount and by card

R15 = recipe("15-spend-by-subaccount-and-card.py")
CARD_1 = "00000000-0000-4000-8000-000000000c01"
CARD_2 = "00000000-0000-4000-8000-000000000c02"
_spend_seq = [0]


def spend(**fields: Any) -> Dict[str, Any]:
    t = recorded("GET_transactions_id.200.json")
    t.pop("_embedded", None)
    _spend_seq[0] += 1
    t.update({"id": "00000000-0000-4000-8000-0000000002%02d" % _spend_seq[0], "subaccountId": SUBACCOUNT,
              "cardId": CARD_1, "status": "SETTLED", "cardholderBillingCurrency": "USD",
              "cardholderBillingSettledAmount": 0, "cardholderBillingHoldAmount": 0,
              "transactionOccurrenceDate": "2026-11-10", "createdAt": "2026-11-10T12:00:00.000Z"})
    t.update(fields)
    return t


def spend_mock(pages_by_subaccount: Dict[str, List[List[Dict[str, Any]]]]) -> MockAstrada:
    mock = MockAstrada()

    def answer(call: MockCall) -> Any:
        pages = pages_by_subaccount[query(call, "subaccountId") or ""]
        index = int(query(call, "cursor") or 0)
        return 200, page("transactions", pages[index],
                         "/transactions?cursor=%d" % (index + 1) if index + 1 < len(pages) else None)

    mock.respond("list_transactions", handler=answer)
    return mock


@R15
def test_r15_totals_per_currency_refunds_netted_pending_apart(r15: ModuleType) -> None:
    from datetime import date
    from decimal import Decimal
    pages = {
        SUBACCOUNT: [
            [spend(cardholderBillingSettledAmount=0.1),
             spend(cardholderBillingSettledAmount=0.2),
             spend(cardholderBillingSettledAmount=45, cardId=CARD_2),
             spend(cardholderBillingSettledAmount=-5.5, transactionType="CREDIT_01"),  # a refund
             spend(status="PENDING", cardholderBillingHoldAmount=20),
             spend(status="PENDING", cardholderBillingSettledAmount=10, cardholderBillingHoldAmount=2.5)],  # part settled
            [spend(status="PENDING", cardholderBillingHoldAmount=-3, transactionType="CREDIT_01"),  # a pending refund
             spend(status="DECLINED", cardholderBillingHoldAmount=99, cardholderBillingSettledAmount=99),
             spend(status="VOIDED"),
             spend(cardholderBillingCurrency="EUR", cardholderBillingSettledAmount=7.77),
             spend(cardholderBillingSettledAmount=1000, transactionOccurrenceDate="2026-12-01"),  # after the range
             spend(cardholderBillingSettledAmount=3, transactionOccurrenceDate=None, createdAt="2026-11-03T08:00:00.000Z"),
             spend(cardholderBillingSettledAmount=8, cardId=None, network="OPEN_BANKING")],  # bank-sourced, no card
        ],
        OTHER_SUBACCOUNT: [[spend(subaccountId=OTHER_SUBACCOUNT, cardholderBillingCurrency="JPY",
                                  cardholderBillingSettledAmount=1200, cardId=CARD_2)]],
    }
    with spend_mock(pages) as mock:
        report = r15.spend_report(mock.client, [SUBACCOUNT, OTHER_SUBACCOUNT], date(2026, 11, 1), date(2026, 11, 30))
        assert report.by_subaccount == {
            SUBACCOUNT: {"USD": r15.SpendTotals(Decimal("60.8"), Decimal("19.5"), 10),
                         "EUR": r15.SpendTotals(Decimal("7.77"), Decimal(0), 1)},
            OTHER_SUBACCOUNT: {"JPY": r15.SpendTotals(Decimal(1200), Decimal(0), 1)},
        }
        assert str(report.by_subaccount[SUBACCOUNT]["USD"].settled) == "60.8"
        assert report.by_card[CARD_2] == {"USD": r15.SpendTotals(Decimal(45), Decimal(0), 1),
                                          "JPY": r15.SpendTotals(Decimal(1200), Decimal(0), 1)}
        assert report.by_card[r15.NO_CARD] == {"USD": r15.SpendTotals(Decimal(8), Decimal(0), 1)}
        assert operations(mock) == ["list_transactions"] * 3
        assert query(mock.calls[0], "subaccountId") == SUBACCOUNT
        assert query(mock.calls[0], "order") == "desc"
        assert query(mock.calls[0], "limit") == "100"
        assert query(mock.calls[0], "cardId") is None
        assert query(mock.calls[2], "subaccountId") == OTHER_SUBACCOUNT


@R15
def test_r15_stops_at_the_lookback_and_sends_the_card_filter(r15: ModuleType) -> None:
    from datetime import date
    from decimal import Decimal
    pages = {SUBACCOUNT: [
        [spend(cardholderBillingSettledAmount=1, createdAt="2026-11-05T00:00:00.000Z"),
         spend(cardholderBillingSettledAmount=2, createdAt="2026-09-15T00:00:00.000Z", transactionOccurrenceDate="2026-09-15")],
        [spend(cardholderBillingSettledAmount=4)],
    ]}
    with spend_mock(pages) as mock:
        report = r15.spend_report(mock.client, [SUBACCOUNT], date(2026, 11, 1), date(2026, 11, 30), card_id=CARD_1)
        assert report.by_subaccount[SUBACCOUNT]["USD"] == r15.SpendTotals(Decimal(1), Decimal(0), 1)
        assert operations(mock) == ["list_transactions"], "no page after the look-back is read"
        assert query(mock.calls[0], "cardId") == CARD_1
    with spend_mock(pages) as mock:
        everything = r15.spend_report(mock.client, [SUBACCOUNT], date(2026, 11, 1), date(2026, 11, 30), lookback_days=None)
        assert everything.by_subaccount[SUBACCOUNT]["USD"].settled == Decimal(5)
        assert operations(mock) == ["list_transactions"] * 2
