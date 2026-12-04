"""Runs every Python example in README.md and docs/**/*Api.md against the local stand-in API.

README blocks run in order in one namespace (later blocks use the `client` of the first), except a
block after a `<!-- standalone -->` line, which runs on its own so a missing import shows. Each
docs/ example runs on its own. Nothing calls Astrada: "sandbox" and "production" point at the
stand-in (conftest.py).
"""

import base64
import hashlib
import hmac
import json
import re
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BLOCK = re.compile(r"(<!-- standalone -->\n)?```python\n(.*?)\n```", re.S)


def blocks(path):
    return [(bool(m.group(1)), m.group(2)) for m in BLOCK.finditer(path.read_text(encoding="utf-8"))]


DOC_PAGES = [
    page
    for folder in ("docs", "docs/banking", "docs/sandbox")
    for page in sorted((ROOT / folder).glob("*Api.md"))
]
DOC_EXAMPLES = [
    pytest.param(code, id="%s#%d" % (page.relative_to(ROOT), index))
    for page in DOC_PAGES
    for index, (_, code) in enumerate(blocks(page))
]


def run(code, namespace, name):
    exec(compile(code, name, "exec"), namespace)


def sign(secret, body, msg_id="msg_1", timestamp=None, event_type="transaction.created"):
    timestamp = str(int(time.time()) if timestamp is None else timestamp)
    key = base64.b64decode(secret[len("whsec_"):])
    digest = hmac.new(key, f"{msg_id}.{timestamp}.{body}".encode(), hashlib.sha256).digest()
    return {
        "webhook-id": msg_id,
        "webhook-timestamp": timestamp,
        "webhook-signature": "v1," + base64.b64encode(digest).decode(),
        "webhook-event-type": event_type,
        "Content-Type": "application/json",
    }


def check_webhook_app(app, secret, standin):
    """The README's Flask handler answers 204 to a good delivery and 400 to a bad one."""
    main = standin.state.specs[1]
    sample = main.sample({"$ref": "#/components/schemas/transaction"})
    sample["_links"]["self"]["href"] = "/transactions/%s" % sample["id"]  # a real self link
    body = json.dumps(sample)
    web = app.test_client()
    good = web.post("/astrada/webhooks", data=body, headers=sign(secret, body))
    assert good.status_code == 204, good.data
    bad_headers = sign(secret, body)
    bad_headers["webhook-signature"] = "v1," + base64.b64encode(b"x" * 32).decode()
    bad = web.post("/astrada/webhooks", data=body, headers=bad_headers)
    assert bad.status_code == 400
    # Signed, but the header names another type (a transaction body sent as cardholder.updated):
    # kept, then answered 2xx, since a retry would send the same delivery.
    mismatched = sign(secret, body, "msg_m", event_type="cardholder.updated")
    namespace = app.view_functions["astrada_webhook"].__globals__
    # The sample's store is a stub that raises: not kept, so 500 and Astrada delivers it again.
    assert web.post("/astrada/webhooks", data=body, headers=mismatched).status_code == 500
    kept = []
    namespace["keep_delivery"] = lambda raw, headers, problem: kept.append((raw, headers, problem))
    assert web.post("/astrada/webhooks", data=body, headers=mismatched).status_code == 204
    [(raw, headers, problem)] = kept
    assert raw == body.encode()
    # Through a real Flask (Werkzeug) request, whose own header names are title case.
    assert headers["webhook-id"] == "msg_m"
    assert headers["webhook-event-type"] == "cardholder.updated"
    assert "cardholder.updated" in problem
    stale = web.post("/astrada/webhooks", data=body, headers=sign(secret, body, timestamp=1))
    assert stale.status_code == 400
    no_headers = web.post("/astrada/webhooks", data=body, headers={"Content-Type": "application/json"})
    assert no_headers.status_code == 400
    # Signed, but not JSON: from Astrada, and a retry would send the same bytes, so kept and 2xx.
    not_json = "not json {"
    kept.clear()
    assert web.post("/astrada/webhooks", data=not_json,
                    headers=sign(secret, not_json, "msg_j")).status_code == 204
    [(raw, headers, problem)] = kept
    assert raw == not_json.encode() and headers["webhook-id"] == "msg_j" and "not JSON" in problem
    # The same body unsigned is refused as before.
    forged = sign(secret, not_json, "msg_f")
    forged["webhook-signature"] = "v1," + base64.b64encode(b"x" * 32).decode()
    assert web.post("/astrada/webhooks", data=not_json, headers=forged).status_code == 400
    # A signed body the SDK cannot read: never a 2xx until it is stored. The sample's store is a
    # stub that raises, so it answers 500; with a working store it answers 500, then 204 at the limit.
    # A body of the right kind (its self link is a transaction's) that this SDK cannot read.
    unreadable = json.dumps({"_links": {"self": {"href": "/transactions/1"}}, "id": "not-a-uuid"})
    for _ in range(4):
        assert web.post("/astrada/webhooks", data=unreadable, headers=sign(secret, unreadable, "msg_u")).status_code == 500
    stored = []
    namespace["store_unreadable"] = lambda event, raw: stored.append((event.id, raw)) or len(stored)
    codes = [web.post("/astrada/webhooks", data=unreadable, headers=sign(secret, unreadable, "msg_u")).status_code
             for _ in range(3)]
    assert codes == [500, 500, 204] and stored[-1] == ("msg_u", unreadable.encode())
    # Only some messages unreadable: the transaction is handled, the delivery stored, and 204 at once.
    partial = json.loads(body)
    partial["_embedded"] = {"messages": [{"id": "not-a-uuid"}]}
    partial = json.dumps(partial)
    stored.clear()
    assert web.post("/astrada/webhooks", data=partial, headers=sign(secret, partial, "msg_p")).status_code == 204
    assert stored == [("msg_p", partial.encode())]


def test_readme_examples(standin_env, capsys):
    examples = blocks(ROOT / "README.md")
    assert len(examples) >= 10
    shared = {"__name__": "readme"}
    for index, (standalone, code) in enumerate(examples):
        namespace = {"__name__": "readme_standalone"} if standalone else shared
        run(code, namespace, "README.md#%d" % index)
        if "app" in namespace and standalone:
            import os

            check_webhook_app(namespace["app"], os.environ["ASTRADA_WEBHOOK_SECRET"], standin_env)
    out = capsys.readouterr().out
    assert "Send this link:" in out
    assert "Not found:" in out
    assert "sync_bank_link needs banking:admin" in out
    assert "Webhook not kept msg_m NotImplementedError" in out
    assert "Webhook kept msg_m" in out and "Webhook kept msg_j" in out
    # "Test your webhook handler": the signed sample passes the shape check and is handled.
    assert "banklink.completed {'bankLinkId': 'enrollment_792dcb7d', 'bankAccounts': []}" in out


def _operations_declaring_idempotency_key():
    """The generated operations that send an Idempotency-Key header, and the route table the client
    retries under it (both written from the API definition)."""
    from astrada._idempotent_routes import IDEMPOTENT_ROUTES

    header = re.compile(r"_header_params\[['\"]idempotency-key['\"]\]", re.I)
    sources = [path for folder in ("astrada/api", "astrada/banking/api", "astrada/sandbox/api")
               for path in sorted((ROOT / folder).glob("*.py"))
               if header.search(path.read_text(encoding="utf-8"))]
    return sources + [route for routes in IDEMPOTENT_ROUTES.values() for route in routes]


def _idempotency_docs():
    """tools/idempotency_docs.py, which writes the idempotency text from the route table."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("idempotency_docs", ROOT / "tools" / "idempotency_docs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _declared_methods():
    """The client methods that take an Idempotency-Key, from the route table; checked against the
    generated operations so the docs and the code read one list."""
    from astrada._idempotent_routes import IDEMPOTENT_ROUTES

    methods = _idempotency_docs().declared_methods()
    routes = [route for routes in IDEMPOTENT_ROUTES.values() for route in routes]
    assert bool(methods) is bool(_operations_declaring_idempotency_key())
    assert len(methods) >= len(routes), methods
    assert not [m for m in methods if not m.startswith("client.")], "a declared route has no method"
    return methods


def test_readme_idempotency_section_matches_the_operations_that_declare_the_header():
    """Idempotency keys come back to the README with the API definition that declares the header
    (api-spec #714), not before: until then no create takes a key and none is retried. Once some
    operation declares it, the README's section names exactly those methods, and "Retries and
    timeouts" names them as the exception to its POST and PATCH rule."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    mentions = [line for line in readme.splitlines() if re.search(r"idempoten", line, re.I)]
    methods = _declared_methods()
    docs = _idempotency_docs()
    # The rule as tools/idempotency_docs.py writes it for this table, byte for byte.
    assert docs.rewrite_rule(readme, methods) == readme, "README.md's POST and PATCH rule is not the table's"
    assert docs.rewrite_readme(readme, methods) == readme, "README.md's idempotency text is not the table's"
    rule = docs.README_RULE_DECLARED if methods else docs.README_RULE_NONE
    assert rule in " ".join(readme.split()), "README.md's POST and PATCH rule is not the table's"
    if not methods:
        assert mentions == [], "README.md describes idempotency keys, which no operation takes yet"
        return
    assert readme.count(docs.README_HEADING + "\n") == 1
    assert docs.readme_section(methods) in readme, "README.md's idempotency section is not the table's"


def test_readme_idempotency_sample_runs_and_catches_the_in_flight_error(standin_env, monkeypatch, capsys):
    """The section's sample, in the README's shared names (``client``, ``subaccount_id``), on a
    build whose definition may not declare the header yet (the route is patched in): it creates the
    webhook, and when every send answers 409 IDEMPOTENCY_KEY_IN_FLIGHT it catches the error after
    the SDK's retries, all under the sample's one key."""
    import uuid

    import astrada
    from astrada import _idempotency, _idempotent_routes
    from test_client import calls, fail_next

    monkeypatch.setattr(_idempotent_routes, "IDEMPOTENT_ROUTES",
                        {"astrada": [("POST", re.compile(r"^/webhooks$"))], "astrada.banking": []})
    monkeypatch.setattr(_idempotency, "_sleep", lambda seconds: None)
    code = _idempotency_docs().README_SAMPLE.split("```python\n", 1)[1].rsplit("\n```", 1)[0]
    namespace = {"astrada": astrada, "client": astrada.Astrada(environment="sandbox"),
                 "subaccount_id": uuid.UUID("3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b")}
    run(code, namespace, "README idempotency sample")
    assert isinstance(namespace["created"], astrada.WebhookCreateResult)
    assert calls(standin_env, "/webhooks")[-1]["idempotencyKey"] == namespace["webhook_key"]
    fail_next(standin_env, 409, count=3)
    for failure in standin_env.state.fail:
        failure["code"] = "IDEMPOTENCY_KEY_IN_FLIGHT"
    run(code, namespace, "README idempotency sample")
    assert "Still running, retry later: IDEMPOTENCY_KEY_IN_FLIGHT" in capsys.readouterr().out
    assert [c["idempotencyKey"] for c in calls(standin_env, "/webhooks")][-3:] == [namespace["webhook_key"]] * 3


def _readme_with_rule(rule, *sections):
    """A small README: "Retries and timeouts" with the given POST and PATCH row, then sections."""
    docs = _idempotency_docs()
    return "\n".join(["# SDK", "", "## Retries and timeouts", "", "| Request | Retried? |", "|---|---|",
                      "| A `GET` that gets a `503` | twice |", docs.README_RULE_ROW + rule + " |", ""]
                     + list(sections))


def test_rewrite_readme_replaces_an_idempotency_section_that_is_last():
    """A stale "Idempotency keys" section at the end of the README is replaced, not kept beside a
    new copy, and a rerun changes nothing."""
    docs = _idempotency_docs()
    methods = ["client.subaccounts.create"]
    stale = _readme_with_rule(docs.README_RULE_DECLARED, docs.README_BEFORE, "", "Admin text.", "",
                              docs.README_HEADING, "", "An old list of methods.", "")
    text = docs.rewrite_readme(stale, methods)
    assert text.count(docs.README_HEADING + "\n") == 1
    assert "An old list of methods." not in text
    assert docs.readme_section(methods) + docs.README_BEFORE + "\n" in text
    assert docs.rewrite_readme(text, methods) == text
    # With no method declared, the last section goes and nothing takes its place.
    none = docs.rewrite_readme(stale, [])
    assert docs.README_HEADING not in none and "An old list of methods." not in none
    assert docs.README_RULE_NONE in " ".join(none.split())


def test_idempotency_text_stays_short_however_many_methods_take_the_header():
    """The methods are a list, one per line, in the README section only, so it grows no paragraph
    over the README's 80-word rule as more operations declare the header; each docstring is one
    line that links that section, whatever the number of methods."""
    docs = _idempotency_docs()
    methods = ["client.namespace_%d.create_something_long" % i for i in range(40)]
    section = docs.readme_section(methods)
    assert _readme_paragraphs().too_long(section) == []
    for method in methods:
        assert "\n- `%s`\n" % method in section
    for spot in docs.SPOTS:
        text = docs.spot_text(spot, methods)
        assert text == docs.spot_text(spot, methods[:1]), spot.name
        assert " ".join(text.split()) == docs.spot_line(), spot.name
        assert docs.README_SECTION_URL in text and methods[0] not in text, spot.name
        assert max(len(line) for line in text.split("\n")) <= 100, spot.name


def test_readme_idempotency_section_says_how_to_retry_a_create_yourself():
    """The section tells integrators to keep one key across their own retries, and what an
    IdempotencyKeyInFlightError after the SDK's retries means, with a sample that catches it by
    its real name and passes the key back (the sample runs and is type-checked once the section is
    in README.md: test_readme_examples, and the README type check in CI)."""
    import astrada

    docs = _idempotency_docs()
    section = " ".join(docs.readme_section(["client.webhooks.create"]).split())
    assert "Do not wrap these creates in a retry loop of your own" in section
    assert "send the same key on each of your retries" in section
    assert "for up to 60 seconds" in section
    assert "except astrada.IdempotencyKeyInFlightError as e:" in docs.README_SAMPLE
    assert "idempotency_key=webhook_key" in docs.README_SAMPLE
    assert astrada.IdempotencyKeyInFlightError.CODE == "IDEMPOTENCY_KEY_IN_FLIGHT"
    assert "`e.code` is `IDEMPOTENCY_KEY_IN_FLIGHT`" in section
    # The exception each path raises for a bad key, as test_v3_layer's
    # test_a_key_the_api_would_refuse_raises_before_anything_is_sent pins it.
    assert ("Any other raises `ApiValueError` before sending; a `client.<namespace>.api` method raises"
            " pydantic's `ValidationError` instead" in section)
    # The id the reference site's renderer (pdoc, which includes the README in astrada.html) gives
    # the heading, which the docstrings' link ends with.
    pdoc_html = pytest.importorskip("pdoc.render_helpers")
    heading_id = re.search(r'<h2 id="([^"]+)"', pdoc_html.to_html(docs.README_HEADING + "\n")).group(1)
    assert docs.README_SECTION_URL == ("https://fidellimited.github.io/astrada-python/astrada.html#"
                                       + heading_id)


def test_rewrite_readme_raises_a_readable_error_for_a_readme_it_cannot_rewrite():
    """The functions raise IdempotencyDocsError (a test gets a readable failure, not SystemExit)."""
    docs = _idempotency_docs()
    with pytest.raises(docs.IdempotencyDocsError, match="0 retry table rows"):
        docs.rewrite_rule("# SDK\n\nNo rule here.\n", [])
    with pytest.raises(docs.IdempotencyDocsError, match="no longer has the POST and PATCH rule"):
        docs.rewrite_rule(_readme_with_rule("A hand-edited rule."), [])
    with pytest.raises(docs.IdempotencyDocsError, match="Operations that need banking:admin"):
        docs.rewrite_readme(_readme_with_rule(docs.README_RULE_NONE), ["client.subaccounts.create"])


def test_idempotency_docs_command_line_exits_with_the_error_message(monkeypatch):
    """Only the command line (main) turns an IdempotencyDocsError into an exit."""
    docs = _idempotency_docs()

    def fail():
        raise docs.IdempotencyDocsError("idempotency_docs: README.md has no paragraph")

    monkeypatch.setattr(docs, "write", fail)
    with pytest.raises(SystemExit) as raised:
        docs.main()
    assert raised.value.code == "idempotency_docs: README.md has no paragraph"


@pytest.mark.parametrize("code", DOC_EXAMPLES)
def test_doc_example(standin_env, code):
    """Each example runs; one that needs banking:admin, with a stand-in client without it, raises
    ScopeRequiredError naming its scope (and runs with the staff client)."""
    import astrada
    from astrada.banking import _staff_only

    staff = [op for op in _staff_only.OPERATIONS if ".%s(" % op["operation"] in code]
    if not staff:
        run(code, {"__name__": "doc_example"}, "docs example")
        return
    with pytest.raises(astrada.ScopeRequiredError) as raised:
        run(code, {"__name__": "doc_example"}, "docs example")
    assert raised.value.required_scope == staff[0]["scope"]
    assert "The likely cause is that your API client does not have it" in str(raised.value)
    assert "A 403 can also mean the resource is not this account's." in str(raised.value)
    standin_env_staff(standin_env)
    run(code, {"__name__": "doc_example"}, "docs example")


def standin_env_staff(standin):
    import os

    from standin.server import STAFF_CLIENT_ID

    os.environ["ASTRADA_CLIENT_ID"] = STAFF_CLIENT_ID  # monkeypatch restores it after the test


@pytest.mark.parametrize("code", DOC_EXAMPLES)
def test_doc_example_against_the_mock(code, monkeypatch):
    """The same examples on astrada.testing: every operation's canned answer parses."""
    import astrada
    from astrada.testing import MockAstrada

    mock = MockAstrada()
    monkeypatch.setattr(astrada, "Astrada", lambda *args, **kwargs: mock.client)
    monkeypatch.setenv("ASTRADA_ACCOUNT_ID", "a")
    monkeypatch.setenv("ASTRADA_CLIENT_ID", "b")
    monkeypatch.setenv("ASTRADA_CLIENT_SECRET", "c")
    run(code, {"__name__": "doc_example"}, "docs example")
    assert mock.calls and mock.calls[-1].operation is not None


def test_idempotency_docstrings_match_the_operations_that_declare_the_header():
    """The reference (built from these docstrings) says idempotency keys do nothing yet for exactly
    as long as no operation declares the header, and after that links the README section that
    names the methods."""
    import astrada
    from astrada import _idempotency

    note = "No operation in this release's API definition takes the ``Idempotency-Key`` header yet"
    docs = {
        "astrada._idempotency": _idempotency.__doc__,
        "capture_response": astrada.capture_response.__doc__,
        "CapturedResponse.idempotent_replayed": astrada.CapturedResponse.idempotent_replayed.__doc__,
        "IdempotencyKeyInFlightError": astrada.IdempotencyKeyInFlightError.__doc__,
        "IdempotencyKeyReusedError": astrada.IdempotencyKeyReusedError.__doc__,
    }
    script = _idempotency_docs()
    assert sorted(docs) == sorted(spot.name for spot in script.SPOTS)
    methods = _declared_methods()
    expected = script.spot_line()
    for name, doc in docs.items():
        flat = " ".join((doc or "").split())
        if methods:
            assert note not in flat, name
            assert expected in flat, "%s does not link the README's idempotency section" % name
        else:
            assert note in flat, name
    # Each docstring as tools/idempotency_docs.py writes it for this table, byte for byte.
    for spot in script.SPOTS:
        source = (ROOT / spot.file).read_text(encoding="utf-8")
        assert spot.lead + script.spot_text(spot, methods) + spot.end in source, spot.name


def test_banking_docs_readme_names_current_paths_that_resolve():
    """docs/banking/README.md lists each method as client.<group>.api.<method>, the current path
    (the 2.x client.banking path is named only as deprecated), and each one exists, without a
    DeprecationWarning."""
    import warnings

    import astrada

    text = (ROOT / "docs" / "banking" / "README.md").read_text(encoding="utf-8")
    assert "`client.banking.<group>.<method>` still works, but it is deprecated" in text
    paths = re.findall(r"\| \[`(client\.[a-z_.]+)`\]", text)
    assert len(paths) > 10 and not [p for p in paths if p.startswith("client.banking.")]
    client = astrada.Astrada(environment="sandbox", access_token="t")
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        for path in paths:
            target = client
            for part in path.split(".")[1:]:
                target = getattr(target, part)
            assert callable(target), path


def test_readme_upgrading_sections_come_after_the_usage_sections():
    """Every "Upgrading from N.x" section sits after every usage section, just before Reference and
    Versions; its heading (and so its #upgrading-from-2x anchor, which release notes link) stays."""
    headings = [line[3:] for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
                if line.startswith("## ")]
    upgrading = [i for i, h in enumerate(headings) if h.startswith("Upgrading from ")]
    closing = [i for i, h in enumerate(headings) if h in ("Reference", "Versions", "Support", "License")]
    assert "Upgrading from 2.x" in headings
    assert upgrading == list(range(min(upgrading), max(upgrading) + 1))  # together
    assert closing and closing == list(range(max(upgrading) + 1, len(headings)))  # then only these


def _readme_paragraphs():
    """tools/readme_paragraphs.py, loaded by path (tools/ is not a package)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("readme_paragraphs",
                                                  ROOT / "tools" / "readme_paragraphs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_readme_prose_paragraphs_are_short():
    """A README prose paragraph (or list item) over 80 words gets structure: short paragraphs, a list
    or a table (tools/readme_paragraphs.py names any that cannot, with the reason). The README's
    template is checked the same way where it lives."""
    long = _readme_paragraphs().too_long((ROOT / "README.md").read_text(encoding="utf-8"))
    assert long == [], "README.md: paragraphs over 80 words: %s" % long
