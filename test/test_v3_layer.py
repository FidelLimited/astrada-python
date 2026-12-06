"""The 3.0 layer: namespaces, pages, ids, errors, idempotency, webhooks and data that matches the
wire. Rows of the SHIP-7763 SDK plan (C1-C4, C9-C14, C16, E5, E7, E8, D8) name their tests here."""

import inspect
import json
import re
import uuid
import warnings
from datetime import datetime
from pathlib import Path
from typing import Any, List

import pytest
from urllib3.util.retry import Retry

import astrada
from astrada import _idempotency, _idempotent_routes
from astrada._lenient import lenient
from astrada.testing import MockAstrada
from standin.server import ACCOUNT_ID, CLIENT_ID, CLIENT_SECRET

from test_client import TOKEN_PATH, calls, fail_next, make
from test_recorded_responses import TYPES, deserialize, recorded

ROOT = Path(__file__).resolve().parent.parent
RECORDED = Path(__file__).resolve().parent / "recorded"
SECRET = "whsec_" + "c3RhbmRpbiB3ZWJob29rIHNlY3JldCwgMzIgYnl0ZXM="


# C1, C2, C3: one client, plural namespaces, one page shape


def test_c1_cursor_list_returns_a_page_and_list_all_reads_every_page(standin):
    client = make(standin)
    page = client.subaccounts.list(limit=2)
    assert isinstance(page, astrada.Page)
    assert len(page.items) == 2 and page.has_more and page.next_cursor
    following = client.subaccounts.list(limit=2, cursor=page.next_cursor)
    assert following.items[0].id != page.items[0].id
    everything = list(client.subaccounts.list_all(limit=2))
    assert len(everything) == len(standin.state.subaccounts)
    assert len({s.id for s in everything}) == len(everything)


def _offset_page(offset: int, total: int = 5, limit: int = 2) -> Any:
    card = recorded("GET_cards_id.200.json")["body"]
    cards = [dict(card, id=str(uuid.UUID(int=i + 1))) for i in range(offset, min(offset + limit, total))]
    links = {"self": {"href": "/cards?limit=%d&offset=%d" % (limit, offset)}}
    if offset + limit < total:
        links["next"] = {"href": "/cards?limit=%d&offset=%d" % (limit, offset + limit)}
    return {"_links": links, "_embedded": {"cards": cards}, "totalItems": total}


def test_c1_offset_list_gives_the_offset_as_next_cursor():
    with MockAstrada() as mock:
        mock.respond("list_cards", handler=lambda call: (
            200, _offset_page(int(call.query.get("offset", ["0"])[0]))))
        page = mock.client.cards.list(limit=2)
        assert page.has_more and page.next_cursor == "2"
        assert [c.id for c in mock.client.cards.list_all(limit=2)] == [uuid.UUID(int=i) for i in range(1, 6)]
        last = mock.client.cards.list(limit=2, cursor="4")
        assert not last.has_more and last.next_cursor is None


def test_c1_banking_list_reads_its_pagination(standin):
    client = make(standin)
    page = client.bank_links.list()
    assert isinstance(page.items, list)
    assert page.has_more is (page.next_cursor is not None)


def test_c2_namespaces_match_the_vocabulary():
    vocabulary = json.loads((ROOT / "vocabulary.json").read_text())
    client = astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")
    for name in vocabulary["namespaces"]:
        assert hasattr(client, name), name


def test_c3_old_names_still_work_with_a_deprecation_warning(standin):
    client = make(standin)
    with pytest.warns(DeprecationWarning, match="client.card is the 2.x name"):
        assert client.card is not None
    with pytest.warns(DeprecationWarning, match="banking"):
        client.banking.bank_links.list_bank_links()
    with pytest.warns(DeprecationWarning, match="Subaccounts.list_subaccounts"):
        page = client.subaccounts.list_subaccounts(limit=1)
    assert len(page.embedded.subaccounts) == 1
    with pytest.warns(DeprecationWarning, match="NotFoundException is deprecated"):
        assert astrada.NotFoundException is astrada.NotFoundError


def test_c3_old_error_attribute_names_warn_too():
    """e.errors and RateLimitError.retry_after are 2.x names: -W error::DeprecationWarning finds them."""
    error = astrada.RateLimitError(status=429, reason="Too Many Requests",
                                   headers={"Retry-After": "7"}, body='{"errors": [{"field": "x"}]}')
    with pytest.warns(DeprecationWarning, match=r"e\.retry_after is deprecated; use e\.retry_after_seconds"):
        assert error.retry_after == 7.0
    with pytest.warns(DeprecationWarning, match=r"e\.errors is deprecated; use e\.items"):
        assert error.errors == error.items

# C4, E8: keyword-only filters, ids as str or UUID


def test_c4_filters_are_keyword_only(standin):
    client = make(standin)
    with pytest.raises(TypeError):
        client.subaccounts.list(2)  # type: ignore[misc]


def test_e8_ids_take_str_or_uuid_and_a_bad_id_names_the_argument(standin):
    client = make(standin)
    first = client.subaccounts.list(limit=1).items[0]
    by_str = client.subaccounts.get(str(first.id))
    by_uuid = client.subaccounts.get(first.id)
    assert by_str.id == by_uuid.id
    assert calls(standin)[-1]["path"] == calls(standin)[-2]["path"] == "/subaccounts/%s" % first.id
    with pytest.raises(astrada.ApiValueError, match="subaccount_id must be a UUID"):
        client.subaccounts.get("not-a-uuid")


def test_c4_bodies_take_a_dict_of_json_names(standin):
    client = make(standin)
    created = client.webhooks.create(WEBHOOK)
    assert created.secret


# C9: aligned retries; one re-login after a 401


def test_c9_a_408_is_retried_like_429_and_5xx(standin):
    client = make(standin)
    client.subaccounts.list(limit=1)
    before = len(calls(standin, "/subaccounts"))
    fail_next(standin, 408, count=1, retry_after="0")
    client.subaccounts.list(limit=1)
    assert len(calls(standin, "/subaccounts")) - before == 2


def test_c9_a_401_logs_in_again_once_and_resends(standin):
    client = make(standin)
    client.subaccounts.list(limit=1)
    logins = len([c for c in calls(standin) if c["path"].endswith("/token")])
    standin.state.tokens.clear()  # the token is revoked
    client.subaccounts.list(limit=1)
    assert len([c for c in calls(standin) if c["path"].endswith("/token")]) == logins + 1


# C10, E7: unknown values and country codes are kept as sent


def test_c10_an_unknown_enum_value_is_kept_raw():
    with MockAstrada() as mock:
        body = recorded("GET_transactions_id.200.json")["body"]
        body["status"] = "BRAND_NEW_STATUS"
        mock.respond("get_transaction", body=body)
        transaction = mock.client.transactions.get(body["id"])
        assert transaction.status == "BRAND_NEW_STATUS"
        assert transaction.to_json_dict()["status"] == "BRAND_NEW_STATUS"


def test_e7_a_country_code_the_definition_does_not_list_survives_a_round_trip():
    client = astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")
    wire = recorded("GET_subaccounts_id.200.json")["body"]
    assert "DNK" in json.dumps(wire)
    with lenient():
        model = deserialize(client, "GET_subaccounts_id.200.json")
    assert json.dumps(model.to_json_dict()).count('"DNK"') == json.dumps(wire).count('"DNK"')


# E5: parse, write back, compare with the wire


def _same_instant(a: Any, b: Any) -> bool:
    if not (isinstance(a, str) and isinstance(b, str)):
        return False
    try:
        return datetime.fromisoformat(a.replace("Z", "+00:00")) == datetime.fromisoformat(b.replace("Z", "+00:00"))
    except ValueError:
        return False


def _diff(wire: Any, back: Any, path: str, out: List[str]) -> None:
    if isinstance(wire, dict) and isinstance(back, dict):
        for key in wire:
            if key not in back:
                out.append("dropped %s/%s" % (path, key))
            else:
                _diff(wire[key], back[key], "%s/%s" % (path, key), out)
        out.extend("added %s/%s" % (path, key) for key in back if key not in wire)
    elif isinstance(wire, list) and isinstance(back, list):
        if len(wire) != len(back):
            out.append("length %s" % path)
        for index, (x, y) in enumerate(zip(wire, back)):
            _diff(x, y, "%s[%d]" % (path, index), out)
    elif wire != back and not _same_instant(wire, back):
        out.append("changed %s: %r -> %r" % (path, wire, back))


ROUND_TRIP_ALLOWED = {
    # Recorded before service-transactions-platform#825: the API sent _links.self as a bare path;
    # the SDK reads it as the href and writes the link object the definition describes.
    "GET_transaction-messages_id.200.json": [
        "changed /_links/self: '/transaction-messages/00000000-0000-4000-8000-000000000144' -> "
        "{'href': '/transaction-messages/00000000-0000-4000-8000-000000000144'}"],
}
"""Recording -> differences accepted on a round trip, each with its reason."""


@pytest.mark.parametrize("name", sorted(TYPES))
def test_e5_every_recording_round_trips_to_the_wire_json(name):
    client = astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")
    with lenient():
        model = deserialize(client, name)
    out: List[str] = []
    _diff(recorded(name)["body"], model.to_json_dict(), "", out)
    assert out == ROUND_TRIP_ALLOWED.get(name, []), out


def test_e5_null_and_absent_stay_apart_on_write():
    params = astrada.SubaccountUpdateParams.from_dict({"name": "Shop", "externalId": None})
    assert params.to_dict() == {"name": "Shop", "externalId": None}
    assert astrada.SubaccountUpdateParams(name="Shop").to_dict() == {"name": "Shop"}


# C11, C12, D8, test signing: webhooks


def _event_samples():
    """Every ```json fence directly under a `## <event type>` heading of the Event Types reference
    (api-spec reference/event-types.md, copied at the pinned commit), as api-spec's own check reads
    them, then of undocumented-events.md (bodies the API sends that the reference leaves out)."""
    return _samples_in("event-types.md") + _samples_in("undocumented-events.md")


def _samples_in(name):
    text = (RECORDED / name).read_text(encoding="utf-8")
    samples = []
    current = None
    for line_no, line in enumerate(text.splitlines()):
        heading = re.match(r"^(#{2,3}) (.+?)\s*$", line)
        if heading:
            current = heading.group(2) if heading.group(1) == "##" and heading.group(2) in astrada.webhooks.EVENT_TYPES else None
            continue
        fence = re.match(r"^```json(?: ([a-z._]+))?\s*$", line)
        if fence:
            kind = fence.group(1) or current
            if kind:
                end = text.splitlines()[line_no + 1:].index("```")
                body = "\n".join(text.splitlines()[line_no + 1:line_no + 1 + end])
                samples.append(pytest.param(kind, body, id="%s@%s:%d" % (kind, name, line_no + 1)))
    return samples


SAMPLES = _event_samples()


def test_d8_the_reference_has_samples_for_the_typed_events():
    kinds = {p.values[0] for p in SAMPLES}
    # transactionmessage.created has its sample under a ### subsection (a partial payload), which
    # api-spec's own check skips too.
    assert set(astrada.webhooks.EVENT_MODELS) - {"transactionmessage.created"} <= kinds
    assert len(SAMPLES) >= 15


def _resource(event_type: str) -> str:
    """created and updated of one resource share a body; the other types are each their own."""
    if event_type.startswith("transaction.match."):
        return "transaction.match"  # created and deleted: no rule may ask for a field to be absent
    for suffix in (".created", ".updated"):
        if event_type.endswith(suffix) and event_type.split(".")[0] in (
                "transaction", "cardsubscription"):
            return event_type[: -len(suffix)]
    return event_type


@pytest.mark.parametrize("event_type,body", SAMPLES)
def test_d8_every_docs_sample_fits_its_own_type_and_no_other_resources(event_type, body):
    parsed = json.loads(body)
    fits = {t for t in astrada.webhooks.EVENT_TYPES if astrada.webhooks.event_type_fits(t, parsed)}
    assert {_resource(t) for t in fits} == {_resource(event_type)}, fits


@pytest.mark.parametrize("event_type,body", SAMPLES)
def test_d8_every_docs_sample_is_read_by_the_webhook_handler(event_type, body):
    handler = astrada.WebhookHandler(SECRET)
    seen = []
    handler.on(event_type)(seen.append)
    event = handler.handle(body, astrada.sign_test_webhook(SECRET, body, event_type=event_type))
    assert seen == [event]
    assert not event.unreadable, (event.unreadable_field, event.unreadable_problem)
    model = astrada.webhooks.EVENT_MODELS.get(event_type)
    if model is not None:
        assert isinstance(event.data, model)
    else:
        assert event.data == json.loads(body)


def test_d8_every_event_type_has_a_payload_model():
    assert set(astrada.webhooks.EVENT_PAYLOAD_MODELS) == set(astrada.webhooks.EVENT_TYPES)
    kinds = {p.values[0] for p in SAMPLES}
    # Every type has a sample to read it with, except transactionmessage.created (its sample is
    # under a ### subsection; a real delivery is read in test_webhooks).
    assert set(astrada.webhooks.EVENT_TYPES) - {"transactionmessage.created"} <= kinds


@pytest.mark.parametrize("strict", [False, True], ids=["lenient", "strict"])
@pytest.mark.parametrize("event_type,body", SAMPLES)
def test_d8_every_docs_sample_has_a_typed_payload_and_data_is_unchanged(event_type, body, strict):
    event = astrada.WebhookHandler(SECRET, strict=strict).handle(
        body, astrada.sign_test_webhook(SECRET, body, event_type=event_type))
    model = astrada.webhooks.EVENT_PAYLOAD_MODELS[event_type]
    assert isinstance(event.payload, model)
    assert event.payload_as(model) is event.payload
    out: List[str] = []
    _diff(json.loads(body), event.payload.to_json_dict(), "", out)
    assert out == [], out
    # data keeps what it always was: the resource model, or the parsed JSON for the others.
    resource = astrada.webhooks.EVENT_MODELS.get(event_type)
    if resource is not None:
        assert isinstance(event.data, resource)
    else:
        assert event.data == json.loads(body) and isinstance(event.data, dict)


def _sample_body(event_type: str) -> str:
    return next(p.values[1] for p in SAMPLES if p.values[0] == event_type)


def _payload_of(event_type: str) -> Any:
    body = _sample_body(event_type)
    return astrada.verify_webhook(
        body, astrada.sign_test_webhook(SECRET, body, event_type=event_type), SECRET, strict=True)


def test_d8_bank_link_completed_payload():
    event = _payload_of("banklink.completed")
    link = event.payload_as(astrada.BankLinkCompletedWebhookPayload)
    assert link is not None and link.bank_link_id == "enrollment_amex_7f2c"
    account = link.bank_accounts[0]
    assert account.id == uuid.UUID("059d5e6a-cfb1-46e6-ab84-6586582b6b58")
    assert account.card_ids == [uuid.UUID("9e107d9d-372b-4d1a-9f4a-654321abcdef")]
    assert account.cards is not None and account.cards[0].enrollment_type == "bank-feed"
    assert event.data["bankLinkId"] == "enrollment_amex_7f2c"  # indexed as a dict, as before


def test_d8_bank_account_state_changed_payload():
    event = _payload_of("bankaccount.state_changed")
    account = event.payload_as(astrada.BankAccountStateChangedWebhookPayload)
    assert account is not None
    assert account.bank_account_id == uuid.UUID("3a8f2c1d-5e7b-4d9a-b6c8-9f0e1d2a3b4c")
    assert (account.state, account.previous_state, account.reason) == (
        "auth_required", "active", "consent_expiring")
    assert account.expires_at is not None and account.expires_at.tzinfo is not None
    assert event.data["state"] == "auth_required"


def test_d8_network_bulk_feed_state_changed_payload():
    event = _payload_of("networkbulkfeed.statechanged")
    feed = event.payload_as(astrada.NetworkBulkFeedWebhookPayload)
    assert feed is not None
    assert feed.id == uuid.UUID("884820d4-1b11-4dfd-ab83-988f754712da")
    assert (feed.network, feed.old_state, feed.new_state) == ("MASTERCARD", "submitted", "active")
    assert feed.links.var_self.href == "/network-bulk-feeds/884820d4-1b11-4dfd-ab83-988f754712da"
    assert event.data["newState"] == "active"


def test_d8_merchant_enrichment_payload():
    event = _payload_of("enrichment.merchant.created")
    enrichment = event.payload_as(astrada.MerchantEnrichmentWebhookPayload)
    assert enrichment is not None
    assert enrichment.merchant.name == "Amazon"
    assert enrichment.location is not None and enrichment.location.city == "New York"
    assert event.data["merchant"]["name"] == "Amazon"


def test_d8_a_payload_is_none_when_the_body_does_not_fit_or_the_type_is_unknown():
    # A banklink.completed body whose bankAccounts is not a list fits the shape check (the keys are
    # there) but not the model: the handler still gets data as the parsed JSON, payload is None.
    body = json.dumps({"bankLinkId": "enrollment_1", "bankAccounts": "not a list"})
    event = astrada.verify_webhook(
        body, astrada.sign_test_webhook(SECRET, body, event_type="banklink.completed"), SECRET)
    assert event.payload is None and not event.unreadable
    assert event.payload_as(astrada.BankLinkCompletedWebhookPayload) is None
    assert event.data == json.loads(body)
    newer = json.dumps({"id": "x"})
    event = astrada.verify_webhook(
        newer, astrada.sign_test_webhook(SECRET, newer, event_type="later.event"), SECRET)
    assert event.payload is None and event.data == {"id": "x"}
    # payload_as with the wrong model is None, not an error.
    link = json.dumps({"bankLinkId": "enrollment_1", "bankAccounts": []})
    event = astrada.verify_webhook(
        link, astrada.sign_test_webhook(SECRET, link, event_type="banklink.completed"), SECRET)
    assert event.payload_as(astrada.NetworkBulkFeedWebhookPayload) is None


def test_c12_typed_handlers_get_their_event_type_only():
    handler = astrada.WebhookHandler(SECRET)
    got: List[str] = []

    @handler.on("transaction.created")
    def on_transaction(event: astrada.WebhookEvent[astrada.Transaction]) -> None:
        got.append("transaction:" + str(event.data.id))

    @handler.on("*")
    def on_any(event: astrada.WebhookEvent[Any]) -> None:
        got.append("any:" + str(event.type))

    body = json.dumps(recorded("GET_transactions_id.200.json")["body"])
    handler.handle(body, astrada.sign_test_webhook(SECRET, body, event_type="transaction.created"))
    link = json.dumps({"bankLinkId": "enrollment_1", "bankAccounts": []})
    handler.handle(link, astrada.sign_test_webhook(SECRET, link, event_type="banklink.completed"))
    assert got[0].startswith("transaction:") and got[1:] == ["any:transaction.created", "any:banklink.completed"]


def test_c11_an_unreadable_payload_names_the_field_path():
    body = recorded("GET_transactions_id.200.json")["body"]
    body["transactionHoldAmount"] = "not a number"
    raw = json.dumps(body)
    handler = astrada.WebhookHandler(SECRET)
    handler.on("transaction.created")(lambda event: None)
    with pytest.raises(astrada.WebhookPayloadError) as raised:
        handler.handle(raw, astrada.sign_test_webhook(SECRET, raw, event_type="transaction.created"))
    assert raised.value.field == "transactionHoldAmount"
    assert "transactionHoldAmount" in str(raised.value)
    assert raised.value.event.raw == body


def test_sign_test_webhook_passes_verification_and_a_wrong_secret_fails():
    headers = astrada.sign_test_webhook(SECRET, '{"a": 1}', event_type="x.y", msg_id="msg_1")
    event = astrada.verify_webhook('{"a": 1}', headers, SECRET)
    assert (event.id, event.type, event.data) == ("msg_1", "x.y", {"a": 1})
    other = "whsec_" + "b3RoZXIgc2VjcmV0IG9mIDMyIGJ5dGVzIGxvbmcgISE="
    with pytest.raises(astrada.WebhookVerificationError):
        astrada.verify_webhook('{"a": 1}', headers, other)


# C13: User-Agent


def test_c13_user_agent_names_the_sdk_and_version(standin):
    make(standin).subaccounts.list(limit=1)
    assert calls(standin, "/subaccounts")[-1]["userAgent"] == "astrada-python/" + astrada.__version__


# C14: error fields named as in the other SDKs


def test_c14_error_fields(standin):
    client = make(standin, retries=0)
    client.subaccounts.list(limit=1)
    fail_next(standin, 429, count=1, retry_after="7")
    with pytest.raises(astrada.RateLimitError) as raised:
        client.subaccounts.list(limit=1)
    error = raised.value
    assert isinstance(error, astrada.AstradaError)
    assert (error.status, error.retry_after_seconds, error.title) == (429, 7.0, "Standin failure")
    assert error.raw == {"title": "Standin failure", "detail": "Forced by the test"}
    assert error.items == []


def test_c14_a_timeout_is_its_own_error():
    import socket

    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    try:
        client = astrada.Astrada(access_token="t", environment="sandbox", timeout=0.2, retries=0,
                                 base_url="http://127.0.0.1:%d" % listener.getsockname()[1])
        with pytest.raises(astrada.AstradaTimeoutError):
            client.subaccounts.list(limit=1)
    finally:
        listener.close()


def test_c14_a_refused_connection_is_not_a_timeout():
    """urllib3 makes a refused connection a subclass of its ConnectTimeoutError; the SDK does not."""
    import socket

    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    port = listener.getsockname()[1]
    listener.close()  # nothing listens on the port now
    client = astrada.Astrada(access_token="t", environment="sandbox", timeout=2, retries=0,
                             base_url="http://127.0.0.1:%d" % port)
    with pytest.raises(astrada.AstradaConnectionError) as raised:
        client.subaccounts.list(limit=1)
    assert not isinstance(raised.value, astrada.AstradaTimeoutError)
    assert raised.value.status == 0

# C16: oneOf results and params without wrappers


def _sample(spec_file: str, schema: str) -> Any:
    from standin.server import Spec, _load

    spec = Spec(_load(spec_file))
    return spec.sample({"$ref": "#/components/schemas/" + schema})


def test_c16_a_one_of_result_is_the_variant():
    with MockAstrada() as mock:
        params = _sample("openapi-main.json", "network-bulk-enrollment-create-params")
        params["bin"] = "411111"
        result = mock.client.network_bulk_enrollments.create(params)
        assert isinstance(result, (astrada.NetworkBulkEnrollment, astrada.NetworkBulkEnrollmentSummary))


def test_c16_one_of_params_take_the_variant():
    with MockAstrada() as mock:
        disconnect = astrada.banking.BankAccountDisconnect.from_dict(
            _sample("openapi-banking.json", "bank-account-disconnect"))
        mock.client.bank_accounts.update(str(uuid.uuid4()), disconnect)
        assert mock.calls[-1].method == "PATCH" and mock.calls[-1].body == disconnect.to_json_dict()
        feed = astrada.NetworkBulkFeedCreateVisa.from_dict(
            _sample("openapi-main.json", "network-bulk-feed-create-visa"))
        mock.client.network_bulk_feeds.create(feed)
        assert mock.calls[-1].body == feed.to_json_dict()


# Idempotency-Key: made-up routes tables, so these tests hold whichever creates the definition
# declares (api-spec #714 declares every public create)


@pytest.fixture
def webhooks_declare_the_key(monkeypatch):
    monkeypatch.setattr(_idempotent_routes, "IDEMPOTENT_ROUTES",
                        {"astrada": [("POST", re.compile(r"^/webhooks$"))], "astrada.banking": []})
    monkeypatch.setattr(_idempotency, "_sleep", lambda seconds: None)


WEBHOOK = {"url": "https://example.com/hook", "eventTypes": ["transaction.created"],
           "subaccountId": "3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b"}


def test_a_declared_create_sends_a_key_and_is_retried_under_it(standin, webhooks_declare_the_key):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 503, count=1, retry_after="0")
    client.webhooks.create(WEBHOOK)
    posts = calls(standin, "/webhooks")
    assert len(posts) == 2 and posts[0]["idempotencyKey"] and posts[0]["idempotencyKey"] == posts[1]["idempotencyKey"]


def test_a_declared_create_takes_the_callers_key_and_retries_while_in_flight(standin, webhooks_declare_the_key):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 409, count=2)
    standin.state.fail[-2]["code"] = standin.state.fail[-1]["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    client.webhooks.create(WEBHOOK, idempotency_key="my-key-1")
    assert [c["idempotencyKey"] for c in calls(standin, "/webhooks")] == ["my-key-1"] * 3


def test_a_declared_create_refused_with_401_logs_in_again_and_resends_the_same_key(
        standin, webhooks_declare_the_key):
    """A route patched in (none is declared yet): a 401 on a create that takes a key makes the
    client log in again and send it once more under the same key, so the API can tell it is the
    same create."""
    client = make(standin)
    client.subaccounts.list(limit=1)  # log in first
    logins = len(calls(standin, TOKEN_PATH))
    fail_next(standin, 401, count=1)
    client.webhooks.create(WEBHOOK, idempotency_key="key-401")
    posts = calls(standin, "/webhooks")
    assert [c["idempotencyKey"] for c in posts] == ["key-401", "key-401"]
    assert len(calls(standin, TOKEN_PATH)) == logins + 1
    # Without a key of the caller's, the generated key is the same on the resend too.
    fail_next(standin, 401, count=1)
    client.webhooks.create(WEBHOOK)
    generated = [c["idempotencyKey"] for c in calls(standin, "/webhooks")][2:]
    assert len(generated) == 2 and generated[0] and generated[0] == generated[1]


def test_the_in_flight_loop_and_the_status_retries_combine_under_one_key(
        standin, webhooks_declare_the_key):
    """A route patched in (none is declared yet). Each send of a declared create carries urllib3's
    own retries (a 5xx is retried twice); a 409 IDEMPOTENCY_KEY_IN_FLIGHT that comes back from them
    starts send_create's loop, which sends again under the same key."""
    client = make(standin)
    client.subaccounts.list(limit=1)  # log in first
    fail_next(standin, 503, count=2, retry_after="0")
    fail_next(standin, 409, count=1)
    standin.state.fail[-1]["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    client.webhooks.create(WEBHOOK, idempotency_key="key-mix")
    # 503, 503 (urllib3's retries), 409 in flight (returned to the loop), then the loop's resend.
    assert [c["idempotencyKey"] for c in calls(standin, "/webhooks")] == ["key-mix"] * 4
    # 5xx answers alone never reach the loop: three sends (the first and two retries), then raised.
    fail_next(standin, 503, count=3, retry_after="0")
    with pytest.raises(astrada.ServerError):
        client.webhooks.create(WEBHOOK, idempotency_key="key-5xx")
    assert len([c for c in calls(standin, "/webhooks") if c["idempotencyKey"] == "key-5xx"]) == 3


@pytest.fixture
def two_layer_waits(standin, webhooks_declare_the_key, monkeypatch):
    """A route patched in (none is declared yet), before the first idempotent route ships, with the
    loop's waits and urllib3's waits recorded instead of slept, and a client already logged in."""
    from astrada._retry import AstradaRetry

    loop_waits: List[float] = []
    monkeypatch.setattr(_idempotency, "_sleep", loop_waits.append)
    status_waits: List[float] = []
    monkeypatch.setattr(AstradaRetry, "sleep",
                        lambda self, response=None: status_waits.append(self.get_backoff_time()))
    client = make(standin)
    client.subaccounts.list(limit=1)  # log in first
    return client, loop_waits, status_waits


def test_a_declared_create_is_sent_a_bounded_number_of_times_with_a_bounded_wait(
        standin, two_layer_waits):
    """The worst case of the two retry layers: every send of the loop meets 503, 503 (urllib3's
    retries), then a 409 in flight. With the default 2 retries that is (1 + 2) * (1 + 2) = 9 sends,
    all under one key, and the loop waits 0.5 s then 1 s before it raises the 409. urllib3 never
    retries the 409 itself (it is not a retry status), so no send is doubled."""
    from astrada._retry import DEFAULT_MAX_RETRIES

    client, loop_waits, status_waits = two_layer_waits
    for _ in range(1 + DEFAULT_MAX_RETRIES):
        fail_next(standin, 503, count=2)
        fail_next(standin, 409, count=1)
        standin.state.fail[-1]["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    with pytest.raises(astrada.IdempotencyKeyInFlightError):
        client.webhooks.create(WEBHOOK, idempotency_key="key-worst")
    posts = calls(standin, "/webhooks")
    assert [c["idempotencyKey"] for c in posts] == ["key-worst"] * 9
    assert standin.state.fail == []  # every scripted answer was used, none left over
    assert loop_waits == [0.5, 1.0]
    # urllib3's own waits, two per send: none before the first retry, then 1 s (the README's rule).
    assert status_waits == [0.0, 1.0] * 3


def test_a_plain_409_on_a_declared_create_is_sent_once_with_no_wait(standin, two_layer_waits):
    """A plain 409 (another conflict) is not in flight: sent once and raised, no wait."""
    client, loop_waits, _ = two_layer_waits
    fail_next(standin, 409, count=1)
    with pytest.raises(astrada.ConflictError) as raised:
        client.webhooks.create(WEBHOOK, idempotency_key="key-conflict")
    assert not isinstance(raised.value, astrada.IdempotencyKeyInFlightError)
    assert len([c for c in calls(standin, "/webhooks") if c["idempotencyKey"] == "key-conflict"]) == 1
    assert loop_waits == []


def test_an_in_flight_409_asking_for_a_long_wait_is_raised_at_once(standin, two_layer_waits):
    """An in-flight 409 that asks for longer than the SDK waits (60 s) is raised at once."""
    client, loop_waits, _ = two_layer_waits
    fail_next(standin, 409, count=1, retry_after="120")
    standin.state.fail[-1]["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    with pytest.raises(astrada.IdempotencyKeyInFlightError):
        client.webhooks.create(WEBHOOK, idempotency_key="key-long")
    assert len([c for c in calls(standin, "/webhooks") if c["idempotencyKey"] == "key-long"]) == 1
    assert loop_waits == []


def test_a_success_after_a_503_ends_both_retry_layers(standin, two_layer_waits):
    """A success after a 503 ends both layers: two sends, nothing resent after the 201."""
    client, loop_waits, _ = two_layer_waits
    fail_next(standin, 503, count=1)
    client.webhooks.create(WEBHOOK, idempotency_key="key-ok")
    assert len([c for c in calls(standin, "/webhooks") if c["idempotencyKey"] == "key-ok"]) == 2
    assert loop_waits == []


def test_a_reused_key_raises_its_error_and_is_not_retried(standin, webhooks_declare_the_key):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 422, count=1)
    standin.state.fail[-1]["code"] = "IDEMPOTENCY_KEY_REUSED"
    with pytest.raises(astrada.IdempotencyKeyReusedError) as raised:
        client.webhooks.create(WEBHOOK, idempotency_key="k")
    assert isinstance(raised.value, astrada.UnprocessableEntityError)
    assert len(calls(standin, "/webhooks")) == 1


def test_a_sandbox_only_delete_through_request_never_gets_a_key_or_a_retry(standin, monkeypatch):
    """Even if every API declared the key on DELETE /subaccounts/{id}, client.request sends the
    sandbox-only delete once, without a key: it goes through the sandbox client (retries=False)."""
    route = [("DELETE", re.compile(r"^/subaccounts/[^/]+$"))]
    monkeypatch.setattr(_idempotent_routes, "IDEMPOTENT_ROUTES",
                        {"astrada": route, "astrada.banking": route, "astrada.sandbox": route})
    monkeypatch.setattr(_idempotency, "_sleep", lambda seconds: None)
    sandbox = make(standin, sandbox_base_url=True)
    sandbox.subaccounts.list(limit=1)  # log in first
    path = "/subaccounts/00000000-0000-4000-8000-000000000001"
    fail_next(standin, 503, count=1, retry_after="0")
    with pytest.raises(astrada.ServerError):
        sandbox.request("DELETE", path)
    deletes = calls(standin, path)
    assert len(deletes) == 1 and not deletes[0].get("idempotencyKey")


def test_an_undeclared_create_is_sent_once_and_gets_no_key(standin, no_create_declares_the_key):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 503, count=1)
    with pytest.raises(astrada.ServerError):
        client.webhooks.create(WEBHOOK)
    posts = calls(standin, "/webhooks")
    assert len(posts) == 1 and posts[0]["idempotencyKey"] is None


# The seven creates api-spec a6ae43dc7a72 declares the header on: (method, path, the namespace call).
# The route table is patched in, so the tests hold on a build whose definition does not declare it
# yet; test_the_seven_creates_cover_the_declared_routes keeps the list in step once it does.
SUBACCOUNT = "3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b"
SEVEN_CREATES = [
    ("/enrollment-links", lambda client, **kw: client.enrollment_links.create(
        _sample("openapi-main.json", "enrollment-link-create-params"), **kw)),
    ("/subaccounts/%s/team-link" % SUBACCOUNT, lambda client, **kw: client.enrollment_links.create_team_link(
        SUBACCOUNT, **kw)),
    ("/network-bulk-enrollments", lambda client, **kw: client.network_bulk_enrollments.create(
        dict(_sample("openapi-main.json", "network-bulk-enrollment-create-params"), bin="411111"), **kw)),
    ("/network-bulk-confirmations", lambda client, **kw: client.network_bulk_enrollments.create_confirmation(
        dict(_sample("openapi-main.json", "network-bulk-confirmation-create-params"), bin="41111111"), **kw)),
    ("/network-bulk-feeds", lambda client, **kw: client.network_bulk_feeds.create(
        astrada.NetworkBulkFeedCreateVisa.from_dict(_sample("openapi-main.json", "network-bulk-feed-create-visa")),
        **kw)),
    ("/subaccounts", lambda client, **kw: client.subaccounts.create(
        _sample("openapi-main.json", "subaccount-create-params"), **kw)),
    ("/webhooks", lambda client, **kw: client.webhooks.create(WEBHOOK, **kw)),
]


def _route(path: str) -> str:
    """The route table's pattern for ``path``, in the form astrada/_idempotent_routes.py has."""
    return "^" + re.escape(path.replace(SUBACCOUNT, "{id}")).replace(r"\{id\}", "[^/]+") + "$"


@pytest.fixture
def seven_creates_declare_the_key(monkeypatch):
    routes = [("POST", re.compile(_route(path))) for path, _ in SEVEN_CREATES]
    monkeypatch.setattr(_idempotent_routes, "IDEMPOTENT_ROUTES", {"astrada": routes, "astrada.banking": []})
    monkeypatch.setattr(_idempotency, "_sleep", lambda seconds: None)


def test_the_seven_creates_cover_the_declared_routes():
    """Once the definition declares the header, its route table matches exactly these seven creates'
    paths, one route each (a new one gets a row in SEVEN_CREATES, so the tests below cover it).
    Compared by the paths each route matches, not by its regex source."""
    declared = [regex for verb, regex in _idempotent_routes.IDEMPOTENT_ROUTES["astrada"] if verb == "POST"]
    if not declared:
        pytest.skip("this SDK's definition declares no Idempotency-Key header yet")
    paths = [path for path, _ in SEVEN_CREATES]
    assert len(declared) == len(paths)
    for regex in declared:
        assert [path for path in paths if regex.match(path)] != [], regex.pattern
    for path in paths:
        assert len([regex for regex in declared if regex.match(path)]) == 1, path
    # Near misses the routes must not take: a GET-style item path, a longer path, another id shape.
    for path in ["/webhooks/%s" % SUBACCOUNT, "/subaccounts/%s" % SUBACCOUNT, "/enrollment-links/x",
                 "/subaccounts/%s/team-link/x" % SUBACCOUNT]:
        assert not [regex for regex in declared if regex.match(path)], path


@pytest.mark.parametrize("path,create", SEVEN_CREATES, ids=[p.split("/")[-1] for p, _ in SEVEN_CREATES])
def test_each_declared_create_sends_a_key_and_keeps_it_on_a_retry_after_a_503(
        standin, seven_creates_declare_the_key, path, create):
    client = make(standin)
    client.subaccounts.list(limit=1)  # log in first
    fail_next(standin, 503, count=1, retry_after="0")
    create(client)
    posts = [c for c in calls(standin, path) if c["method"] == "POST"]
    assert len(posts) == 2
    assert posts[0]["idempotencyKey"] and posts[0]["idempotencyKey"] == posts[1]["idempotencyKey"]
    uuid.UUID(posts[0]["idempotencyKey"])  # the SDK's own key is a new UUID
    # The caller's key, the same way.
    fail_next(standin, 503, count=1, retry_after="0")
    create(client, idempotency_key="caller-key-1")
    assert [c["idempotencyKey"] for c in calls(standin, path) if c["method"] == "POST"][2:] == ["caller-key-1"] * 2


@pytest.mark.parametrize("path,create", SEVEN_CREATES, ids=[p.split("/")[-1] for p, _ in SEVEN_CREATES])
def test_an_in_flight_409_is_retried_under_one_key_then_raised_as_the_conflict(
        standin, seven_creates_declare_the_key, path, create):
    """A 409 IDEMPOTENCY_KEY_IN_FLIGHT on every send: the first send and the default two retries,
    all under the same key, then IdempotencyKeyInFlightError (a ConflictError) with its code."""
    from astrada._retry import DEFAULT_MAX_RETRIES

    client = make(standin)
    client.subaccounts.list(limit=1)  # log in first
    fail_next(standin, 409, count=1 + DEFAULT_MAX_RETRIES)
    for failure in standin.state.fail:
        failure["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    with pytest.raises(astrada.IdempotencyKeyInFlightError) as raised:
        create(client, idempotency_key="key-in-flight")
    assert isinstance(raised.value, astrada.ConflictError)
    assert raised.value.status == 409 and raised.value.code == "IDEMPOTENCY_KEY_IN_FLIGHT"
    posts = [c for c in calls(standin, path) if c["method"] == "POST"]
    assert [c["idempotencyKey"] for c in posts] == ["key-in-flight"] * (1 + DEFAULT_MAX_RETRIES)
    assert standin.state.fail == []


@pytest.mark.parametrize("bad", ["has space", "caf\u00e9", "tab\tkey", "x" * 256, 42, 0])
def test_a_key_the_api_would_refuse_raises_before_anything_is_sent(standin, seven_creates_declare_the_key, bad):
    """The definition's rule for Idempotency-Key (1 to 255 characters, pattern ^[\\x21-\\x7E]+$) is
    checked before sending: by the namespace methods (ApiValueError) and by the generated methods'
    idempotency_key parameter, once the definition declares it (pydantic's ValidationError)."""
    import pydantic

    client = make(standin)
    client.subaccounts.list(limit=1)  # log in first
    before = len(standin.state.log)
    subaccount = _sample("openapi-main.json", "subaccount-create-params")
    with pytest.raises(astrada.ApiValueError, match="idempotency_key must be 1 to 255 printable ASCII"):
        client.webhooks.create(WEBHOOK, idempotency_key=bad)
    with pytest.raises(astrada.ApiValueError, match="idempotency_key must be 1 to 255 printable ASCII"):
        client.subaccounts.create(subaccount, idempotency_key=bad)
    # The generated methods (client.<namespace>.api), as the README's "Idempotency keys" says:
    # pydantic's ValidationError naming the parameter, as for their other parameters.
    generated = [
        (client.webhooks.api.create_webhook, astrada.WebhookCreateParams.from_dict(WEBHOOK)),
        (client.subaccounts.api.create_subaccount, astrada.SubaccountCreateParams.from_dict(subaccount)),
    ]
    for method, body in generated:
        if "idempotency_key" not in inspect.signature(method).parameters:
            continue  # the definition does not declare the header yet
        with pytest.raises(pydantic.ValidationError, match="idempotency_key") as raised:
            method(body, idempotency_key=bad)
        assert not isinstance(raised.value, astrada.ApiValueError)
    assert len(standin.state.log) == before
    # The longest and the widest keys the rule allows are sent as given.
    for good in ["x" * 255, "".join(chr(c) for c in range(0x21, 0x7F))]:
        client.webhooks.create(WEBHOOK, idempotency_key=good)
        assert calls(standin, "/webhooks")[-1]["idempotencyKey"] == good


def test_the_key_rule_is_the_definitions():
    """_idempotency.KEY_PATTERN is the Idempotency-Key schema of the definition, once it has one."""
    document = json.loads((ROOT / "test" / "standin" / "openapi-main.json").read_text(encoding="utf-8"))
    parameter = document.get("components", {}).get("parameters", {}).get("idempotency-key")
    if parameter is None:
        pytest.skip("this SDK's definition has no Idempotency-Key parameter yet")
    schema = parameter["schema"]
    assert (schema["minLength"], schema["maxLength"], schema["pattern"]) == (1, 255, r"^[\x21-\x7E]+$")
    assert _idempotency.KEY_PATTERN.pattern == r"[\x21-\x7E]{1,255}"


def test_idempotent_replayed_is_readable(standin, webhooks_declare_the_key):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 201, count=1)
    standin.state.fail[-1]["headers"] = {"Idempotent-Replayed": "true"}
    with astrada.capture_response() as response:
        client.webhooks.create(WEBHOOK, idempotency_key="k")
    assert response.idempotent_replayed and response.status == 201
    with astrada.capture_response() as fresh:
        client.webhooks.create(WEBHOOK)
    assert not fresh.idempotent_replayed


def test_every_generated_operation_has_a_namespace_method():
    """No API operation is left reachable only through a deprecated name."""
    from astrada import resources

    names = {**resources.NAMESPACES, **resources.BANKING_NAMESPACES}
    covered = set()
    for _, (namespace, api) in names.items():
        source = Path(resources.__file__).read_text()
        for op in [n for n in vars(api) if not n.startswith("_") and not n.endswith(
                ("_with_http_info", "_without_preload_content"))]:
            if "self._api.%s(" % op in source:
                covered.add(op)
            else:
                pytest.fail("%s.%s has no 3.0 method" % (api.__name__, op))
    assert covered


# D10: the README's "Reading transaction times" sample against the recorded real response


def _readme_section_code(heading: str) -> str:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    section = text.split("## " + heading + "\n", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"```python\n(.*?)\n```", section, re.S)[0]


def test_d10_reading_transaction_times_runs_on_the_recorded_response(capsys):
    body = recorded("GET_transaction-messages_id.200.json")["body"]
    with MockAstrada() as mock:
        mock.respond("get_transaction_message", body=body)
        exec(compile(_readme_section_code("Reading transaction times"), "README", "exec"),
             {"client": mock.client})
    out = capsys.readouterr().out
    wall_time = body["dateTime"]
    expected = ("local time, no zone (the merchant's for Mastercard): " if not wall_time.endswith("Z")
                else "UTC: ")
    assert expected + datetime.fromisoformat(wall_time.replace("Z", "+00:00")).isoformat() in out
    assert "recorded: " in out


# A required field the body leaves out: None by default, an error naming its path when strict


def test_a_missing_required_field_reads_as_none_and_strict_names_its_path():
    body = recorded("GET_transactions_id.200.json")["body"]
    del body["subaccountId"]
    with MockAstrada() as mock:
        mock.respond("get_transaction", body=body)
        transaction = mock.client.transactions.get(body["id"])
        assert transaction.subaccount_id is None
        assert "subaccountId" not in transaction.to_json_dict()  # still absent when written
    strict_client = astrada.Astrada(environment="sandbox", account_id="a", client_id="b",
                                    client_secret="c", strict=True)
    with MockAstrada(strict_client) as mock:
        mock.respond("get_transaction", body=body)
        with pytest.raises(astrada.ResponseValidationError) as raised:
            mock.client.transactions.get(body["id"])
        assert raised.value.field == "subaccountId"


def test_a_webhook_missing_a_required_field_is_read_unless_strict():
    body = recorded("GET_transactions_id.200.json")["body"]
    del body["transactionOccurrenceDate"]
    raw = json.dumps(body)
    headers = astrada.sign_test_webhook(SECRET, raw, event_type="transaction.created")
    default = astrada.WebhookHandler(SECRET)
    seen: List[Any] = []
    default.on("transaction.created")(seen.append)
    default.handle(raw, headers)
    assert seen[0].data.transaction_occurrence_date is None
    strict = astrada.WebhookHandler(SECRET, strict=True)
    strict.on("transaction.created")(seen.append)
    with pytest.raises(astrada.WebhookPayloadError) as raised:
        strict.handle(raw, headers)
    assert raised.value.field == "transactionOccurrenceDate"


def test_a_nested_missing_field_is_read_as_none_too():
    body = recorded("GET_subaccounts_id.200.json")["body"]
    del body["_links"]["self"]["href"]
    with MockAstrada() as mock:
        mock.respond("get_subaccount", body=body)
        assert mock.client.subaccounts.get(body["id"]).links.var_self.href is None


# C16: oneOf fields of plain values read as the value itself (as in the TS and Java SDKs)


@pytest.mark.parametrize("model_name", [
    "CreateSubaccountConfigurationsVISA", "CreateSubaccountConfigurationsMASTERCARD",
    "CreateSubaccountConfigurationsAMEX"])
@pytest.mark.parametrize("countries", [["USA", "CAN"], "*"])
def test_c16_countries_read_as_the_list_or_the_wildcard(model_name, countries):
    model = getattr(astrada, model_name)
    with lenient():
        read = model.from_dict({"countries": countries})
    assert read.countries == countries and type(read.countries) is type(countries)
    assert read.to_json_dict() == {"countries": countries}
    assert model(countries=countries).countries == countries  # built by hand, the same


def test_c16_countries_still_check_a_value_you_send_and_keep_an_unknown_one_read():
    with pytest.raises(ValueError):
        astrada.CreateSubaccountConfigurationsVISA(countries=["NOT-A-CODE"])
    with lenient():
        read = astrada.CreateSubaccountConfigurationsVISA.from_dict({"countries": ["USA", "NEW"]})
    assert read.countries == ["USA", "NEW"]


@pytest.mark.parametrize("card_value,bank_value", [(12.5, "12.50"), ("ACME COFFEE", 3)])
def test_c16_match_reason_values_read_as_the_number_or_string(card_value, bank_value):
    reason = {"type": "Amount", "score": 0.4, "cardValue": card_value, "bankValue": bank_value}
    match = astrada.banking.TransactionMatchReason.from_dict(reason)
    assert match.card_value == card_value and match.bank_value == bank_value
    assert {k: v for k, v in match.to_json_dict().items() if k in ("cardValue", "bankValue")} == {
        "cardValue": card_value, "bankValue": bank_value}


# Correlation and request ids (PLAN "Correlation and request ids", Peter 2026-12-01)


def test_every_call_sends_a_new_correlation_id(standin):
    client = make(standin)
    client.subaccounts.list(limit=1)
    client.subaccounts.list(limit=1)
    sent = [c["correlationId"] for c in calls(standin, "/subaccounts")]
    assert len(sent) == 2 and all(uuid.UUID(s) for s in sent) and sent[0] != sent[1]


def test_a_retried_call_keeps_its_correlation_id(standin):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 503, count=1, retry_after="0")
    client.subaccounts.list(limit=1)
    standin.state.tokens.clear()  # the 401 re-login resends the call
    client.subaccounts.list(limit=1)
    sent = [c["correlationId"] for c in calls(standin, "/subaccounts")][1:]
    assert len(sent) == 4 and sent[0] == sent[1] and sent[2] == sent[3] and sent[1] != sent[2]


def test_an_idempotent_create_keeps_its_correlation_id_on_its_retries(standin, webhooks_declare_the_key):
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 409, count=1)
    standin.state.fail[-1]["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    client.webhooks.create(WEBHOOK, correlation_id="corr-create-1")
    assert [c["correlationId"] for c in calls(standin, "/webhooks")] == ["corr-create-1"] * 2


def test_a_callers_correlation_id_is_sent(standin):
    client = make(standin)
    client.subaccounts.list(limit=1, correlation_id="corr-list-1")
    list(client.subaccounts.list_all(limit=2, correlation_id="corr-all-1"))
    client.request("GET", "/subaccounts", correlation_id="corr-request-1")
    sent = [c["correlationId"] for c in calls(standin, "/subaccounts")]
    assert sent[0] == "corr-list-1" and set(sent[1:-1]) == {"corr-all-1"} and sent[-1] == "corr-request-1"


def test_an_error_carries_both_ids_and_its_text_ends_with_them(standin):
    client = make(standin, retries=0)
    client.subaccounts.list(limit=1)
    fail_next(standin, 404, count=1)
    standin.state.fail[-1]["headers"] = {"x-amzn-requestid": "amzn-req-1"}
    with pytest.raises(astrada.NotFoundError) as raised:
        client.subaccounts.get(str(uuid.uuid4()), correlation_id="corr-err-1")
    error = raised.value
    assert (error.request_id, error.correlation_id) == ("amzn-req-1", "corr-err-1")
    assert str(error).endswith("Request id: amzn-req-1 (correlation id corr-err-1)")


def test_a_call_with_no_answer_still_names_its_correlation_id():
    client = astrada.Astrada(access_token="t", environment="sandbox", retries=0,
                             base_url="http://127.0.0.1:9")
    with pytest.raises(astrada.AstradaConnectionError) as raised:
        client.subaccounts.list(limit=1, correlation_id="corr-down-1")
    assert raised.value.correlation_id == "corr-down-1"
    assert str(raised.value).endswith("Request id: none (correlation id corr-down-1)")


def test_a_route_one_api_declares_is_not_matched_on_the_other(standin, monkeypatch):
    """Review Bot on #157: the routes are kept per API, so the Banking API declaring POST /webhooks
    gives the card API's POST /webhooks no key and no retry."""
    monkeypatch.setattr(_idempotent_routes, "IDEMPOTENT_ROUTES",
                        {"astrada": [], "astrada.banking": [("POST", re.compile(r"^/webhooks$"))]})
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 503, count=1)
    with pytest.raises(astrada.ServerError):
        client.webhooks.create(WEBHOOK)
    posts = calls(standin, "/webhooks")
    assert len(posts) == 1 and posts[0]["idempotencyKey"] is None


def test_an_in_flight_409_asking_for_more_than_60_seconds_ends_the_retries(standin, webhooks_declare_the_key):
    """Review Bot on #157: the same Retry-After rule as astrada._retry."""
    client = make(standin)
    client.subaccounts.list(limit=1)
    fail_next(standin, 409, count=2, retry_after="300")
    for failure in standin.state.fail[-2:]:
        failure["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    with pytest.raises(astrada.IdempotencyKeyInFlightError) as raised:
        client.webhooks.create(WEBHOOK)
    assert raised.value.retry_after_seconds == 300.0
    assert len(calls(standin, "/webhooks")) == 1
    standin.state.fail.clear()


@pytest.mark.parametrize("retries,expected", [
    (None, 2), (0, 0), (3, 3),
    (Retry(total=None, connect=3, status=4), 4), (Retry(total=None, status=None), 2),
    (Retry(total=5), 5)])
def test_in_flight_retries_follow_the_clients_retry_count(retries, expected):
    """Review Bot on #157: a Retry with total=None does not turn the 409 retries off."""
    assert _idempotency.max_retries(retries) == expected


def test_a_catch_all_handler_gets_an_unreadable_delivery_with_its_raw_body():
    """Review Bot on #157: "*" handlers store deliveries; a typed handler still never gets one."""
    body = recorded("GET_transactions_id.200.json")["body"]
    body["transactionHoldAmount"] = "not a number"
    raw = json.dumps(body)
    headers = astrada.sign_test_webhook(SECRET, raw, event_type="transaction.created")
    stored: List[Any] = []
    only_catch_all = astrada.WebhookHandler(SECRET)
    only_catch_all.on("*")(stored.append)
    event = only_catch_all.handle(raw, headers)
    assert stored == [event] and event.unreadable and event.raw == body
    both = astrada.WebhookHandler(SECRET)
    both.on("*")(stored.append)
    typed: List[Any] = []
    both.on("transaction.created")(typed.append)
    with pytest.raises(astrada.WebhookPayloadError):
        both.handle(raw, headers)
    assert len(stored) == 2 and stored[1].raw == body and typed == []


@pytest.mark.parametrize("claimed", ["cardholder.updated", "banktransaction.deleted",
                                     "transactionmessage.created", "cardsubscription.created"])
def test_a_signed_body_sent_under_another_event_type_is_refused(claimed):
    """The event type header is not signed: a genuine transaction body sent as another type is
    refused like a bad signature, and no handler runs (as in the TS and Java SDKs)."""
    raw = json.dumps(recorded("GET_transactions_id.200.json")["body"])
    handler = astrada.WebhookHandler(SECRET)
    ran: List[Any] = []
    handler.on(claimed)(ran.append)
    handler.on("*")(ran.append)
    with pytest.raises(astrada.WebhookEventTypeMismatchError) as raised:
        handler.handle(raw, astrada.sign_test_webhook(SECRET, raw, event_type=claimed))
    assert isinstance(raised.value, astrada.WebhookVerificationError) and ran == []
    assert claimed in str(raised.value)


def test_created_and_updated_of_one_resource_are_chosen_by_the_header():
    """The documented limit: the two bodies look the same, so the header picks."""
    raw = json.dumps(recorded("GET_transactions_id.200.json")["body"])
    event = astrada.verify_webhook(raw, astrada.sign_test_webhook(SECRET, raw, event_type="transaction.updated"), SECRET)
    assert event.type == "transaction.updated" and isinstance(event.data, astrada.Transaction)


def test_an_unknown_name_is_reported_on_the_module_it_was_asked_of():
    """Review Bot on #157: the AttributeError names astrada, not astrada.exceptions."""
    with pytest.raises(AttributeError, match="module 'astrada' has no attribute 'NoSuchThing'"):
        astrada.NoSuchThing  # noqa: B018
    from astrada.banking import exceptions as banking_exceptions

    with pytest.raises(AttributeError, match="'astrada.banking.exceptions' has no attribute 'Nope'"):
        banking_exceptions.Nope  # noqa: B018
    with pytest.warns(DeprecationWarning, match="astrada.banking.exceptions.NotFoundException"):
        assert banking_exceptions.NotFoundException is astrada.NotFoundError


# A body that names its own event type (api-spec #715: a top-level eventType, under the signature)


def test_a_body_with_event_type_is_dispatched_on_it_and_the_header_must_agree():
    body = dict(recorded("GET_transactions_id.200.json")["body"], eventType="transaction.updated")
    raw = json.dumps(body)
    handler = astrada.WebhookHandler(SECRET)
    got: List[Any] = []
    handler.on("transaction.updated")(got.append)
    agreeing = handler.handle(raw, astrada.sign_test_webhook(SECRET, raw, event_type="transaction.updated"))
    assert got == [agreeing] and isinstance(agreeing.data, astrada.Transaction)
    without_header = astrada.sign_test_webhook(SECRET, raw)  # no webhook-event-type at all
    assert handler.handle(raw, without_header).type == "transaction.updated"
    with pytest.raises(astrada.WebhookEventTypeMismatchError) as raised:
        handler.handle(raw, astrada.sign_test_webhook(SECRET, raw, event_type="transaction.created"))
    assert (raised.value.event_type, raised.value.signed_event_type) == (
        "transaction.created", "transaction.updated")
    assert len(got) == 2  # the refused delivery reached no handler
    # .created and .updated, which the shape check cannot tell apart, are told apart by the body.


def test_a_body_without_event_type_keeps_the_shape_check():
    raw = json.dumps(recorded("GET_transactions_id.200.json")["body"])
    assert astrada.verify_webhook(
        raw, astrada.sign_test_webhook(SECRET, raw, event_type="transaction.created"), SECRET
    ).type == "transaction.created"
    with pytest.raises(astrada.WebhookEventTypeMismatchError) as raised:
        astrada.verify_webhook(raw, astrada.sign_test_webhook(SECRET, raw, event_type="cardholder.updated"), SECRET)
    assert raised.value.signed_event_type is None


def test_a_stored_delivery_with_event_type_is_checked_the_same_way():
    body = dict(recorded("GET_transactions_id.200.json")["body"], eventType="transaction.created")
    assert astrada.parse_stored_webhook(body, None, "msg_1", 1764000000).type == "transaction.created"
    with pytest.raises(astrada.WebhookEventTypeMismatchError):
        astrada.parse_stored_webhook(body, "transaction.updated", "msg_1", 1764000000)


def test_errors_raised_before_sending_carry_no_request_or_correlation_id():
    """Only an error from a sent request ends with "Request id ... (correlation id ...)". A value
    refused locally and a sandbox call on a production client sent nothing (as in TS)."""
    production = astrada.Astrada(environment="production", account_id="a", client_id="b", client_secret="c")
    with pytest.raises(astrada.SandboxOnlyError) as sandbox_only:
        production.sandbox.delete_subaccount(str(uuid.uuid4()), correlation_id="corr-local-1")
    with pytest.raises(astrada.ApiValueError) as refused:
        production.enrollment_links.list(subaccount_id=None, correlation_id="corr-local-2")  # type: ignore[arg-type]
    for error in (sandbox_only.value, refused.value):
        assert "Request id" not in str(error) and "correlation id" not in str(error)
        assert error.request_id is None and error.correlation_id is None


# The shape check fails closed, so it must not refuse a valid delivery (Review Bot on #157, round 2;
# the rule shared with TS and Java)


def test_an_absolute_self_href_fits_its_event_type():
    body = recorded("GET_transactions_id.200.json")["body"]
    body["_links"]["self"] = {"href": "https://api.sandbox.astrada.co/transactions/%s" % body["id"]}
    raw = json.dumps(body)
    event = astrada.verify_webhook(raw, astrada.sign_test_webhook(SECRET, raw, event_type="transaction.created"), SECRET)
    assert isinstance(event.data, astrada.Transaction)
    cardholder = {"_links": {"self": {"href": "https://api.astrada.co/cards/c1/cardholder"}}}
    assert astrada.webhooks.event_type_fits("cardholder.updated", cardholder)


def test_a_field_the_api_adds_never_refuses_a_delivery():
    body = {"bankAccountId": "ba_1", "state": "active", "previousState": "pending_reauth",
            "_links": {"self": {"href": "/bank-accounts/ba_1"}}, "addedLater": True}
    raw = json.dumps(body)
    event = astrada.verify_webhook(raw, astrada.sign_test_webhook(SECRET, raw, event_type="bankaccount.state_changed"), SECRET)
    assert event.data == body
    deleted = {"matchId": "m1", "bankTransactionId": "bt1", "reason": "rematch_superseded", "matches": []}
    assert astrada.webhooks.event_type_fits("transaction.match.deleted", deleted)


def test_an_event_type_newer_than_the_sdk_passes_through():
    raw = json.dumps({"anything": 1})
    event = astrada.verify_webhook(raw, astrada.sign_test_webhook(SECRET, raw, event_type="card.frozen"), SECRET)
    assert event.type == "card.frozen" and event.data == {"anything": 1}


def test_with_a_signed_event_type_the_shape_check_is_not_used():
    raw = json.dumps({"eventType": "banklink.completed", "somethingNew": True})
    event = astrada.verify_webhook(raw, astrada.sign_test_webhook(SECRET, raw, event_type="banklink.completed"), SECRET)
    assert event.type == "banklink.completed"


def test_a_one_of_body_without_a_discriminator_needs_one_variants_fields(standin):
    """The TypeScript and Java SDKs' rule and words (UpdateBankAccount)."""
    client = make(standin)
    client.subaccounts.list(limit=1)
    sent = len(calls(standin))
    with pytest.raises(astrada.ApiValueError) as raised:
        client.bank_accounts.update(str(uuid.uuid4()), {"unrelated": True})
    assert str(raised.value) == ('UpdateBankAccount: the body needs "cardIds" (BankAccountCardsUpdate) '
                                 'or "state" (BankAccountDisconnect)')
    with pytest.raises(astrada.ApiValueError, match=r"params\.network is required"):
        client.network_bulk_feeds.create({"networkReference": "1_123_45_6789", "subaccountId": str(uuid.uuid4())})
    assert len(calls(standin)) == sent


# Review Bot on #157, round 3


def test_model_from_dict_outside_a_call_reads_a_missing_nullable_required_field_as_none():
    """Direct from_dict (a stored response read again) behaves as in 2.x and as a client read."""
    body = recorded("GET_transactions_id.200.json")["body"]
    del body["transactionOccurrenceDate"]
    assert astrada.Transaction.from_dict(body).transaction_occurrence_date is None


def test_a_required_body_field_set_to_none_counts_as_missing(standin):
    client = make(standin)
    client.subaccounts.list(limit=1)
    sent = len(calls(standin))
    with pytest.raises(astrada.ApiValueError, match=r"^params\.subaccountId is required$"):
        client.enrollment_links.create({"subaccountId": None, "kind": "cardholder"})
    with pytest.raises(astrada.ApiValueError, match=r"^params\.network is required"):
        client.network_bulk_feeds.create({"network": None, "networkReference": "1_123_45_6789",
                                          "subaccountId": str(uuid.uuid4())})
    assert len(calls(standin)) == sent


def test_a_one_of_body_names_the_field_of_the_variant_it_chose():
    """Not every variant's problems joined: the variant whose required fields the dict has."""
    client = astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")
    with pytest.raises(astrada.ApiValueError) as raised:
        client.bank_accounts.update(str(uuid.uuid4()), {"cardIds": "not-a-list"})
    message = str(raised.value)
    assert message.startswith("params.cardIds") and "BankAccountDisconnect" not in message


def test_every_sandbox_operation_has_a_checked_method():
    """The sandbox methods are written by hand (they check their required parameters); a sandbox
    operation added to the definition without one fails here."""
    import json as _json

    from astrada.client import Sandbox

    spec = _json.loads((ROOT / "test" / "standin" / "openapi-sandbox.json").read_text())
    operations = {re.sub(r"(?<!^)(?=[A-Z])", "_", op["operationId"]).lower()
                  for item in spec["paths"].values() for op in item.values()
                  if isinstance(op, dict) and "operationId" in op}
    assert operations and operations <= set(vars(Sandbox)), operations - set(vars(Sandbox))


def test_a_one_of_body_that_fits_more_than_one_variant_gets_a_clear_error():
    """Review Bot on #157, round 4: never a message asking for fields the caller already sent."""
    client = astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")
    with pytest.raises(astrada.ApiValueError) as raised:
        client.bank_accounts.update(str(uuid.uuid4()), {"cardIds": [str(uuid.uuid4())], "state": "disconnected"})
    assert str(raised.value) == ("params matches more than one of BankAccountCardsUpdate, "
                                 "BankAccountDisconnect; send the fields of one")


def test_c1_card_verifications_list_all_reads_its_one_page_once(monkeypatch):
    """The verifications list takes no cursor: a next link must not make list_all read the page twice."""
    from astrada.resources import Page

    with MockAstrada() as mock:
        calls = []
        page = Page(items=["v1", "v2"], has_more=True, next_cursor="abc")
        monkeypatch.setattr(mock.client.card_verifications, "list",
                            lambda **kwargs: calls.append(kwargs) or page)
        card = uuid.UUID(int=7)
        assert list(mock.client.card_verifications.list_all(card_id=card)) == ["v1", "v2"]
        assert calls == [{"correlation_id": None, "card_id": card, "state": None}]


def test_errors_the_readme_says_are_not_astrada_errors(monkeypatch):
    """README "Errors": what a call raises is an AstradaError; a mistake in your code or setup is not."""
    for name in ("ASTRADA_ACCOUNT_ID", "ASTRADA_CLIENT_ID", "ASTRADA_CLIENT_SECRET"):
        monkeypatch.delenv(name, raising=False)
    import pydantic

    assert issubclass(astrada.WebhookVerificationError, astrada.AstradaError)
    assert issubclass(astrada.WebhookPayloadError, astrada.AstradaError)
    assert issubclass(astrada.AstradaTimeoutError, astrada.AstradaConnectionError)
    sandbox = astrada.Astrada(environment="sandbox", access_token="t")
    mistakes = [
        (ValueError, lambda: astrada.Astrada(environment="staging", access_token="t")),
        (ValueError, lambda: astrada.Astrada(environment="sandbox")),  # no credentials
        (ValueError, lambda: sandbox.sandbox.simulate_bulk_feed_file(type="x", network_reference="1")),
        (ValueError, lambda: astrada.parse_stored_webhook("not json", "transaction.created", "msg_1", 1)),
        (ValueError, lambda: MockAstrada().respond("no_such_operation")),
        (pydantic.ValidationError, lambda: astrada.SubaccountUpdateParams(name=5)),  # type: ignore[arg-type]
        (TypeError, lambda: sandbox.subaccounts.list(2)),  # type: ignore[misc]
    ]
    for kind, mistake in mistakes:
        with pytest.raises(kind) as raised:
            mistake()
        assert not isinstance(raised.value, astrada.AstradaError), raised.value

    # An exception raised in your own handler reaches you unchanged.
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    handler = astrada.WebhookHandler(secret)

    @handler.on("banklink.completed")
    def fails(event: Any) -> None:
        raise LookupError("your own bug")

    body = json.dumps({"bankLinkId": "enrollment_1", "bankAccounts": []})
    with pytest.raises(LookupError):
        handler.handle(body, astrada.sign_test_webhook(secret, body, event_type="banklink.completed"))
