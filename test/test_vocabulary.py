"""vocabulary.json (the Python column of the naming table the three SDKs share) matches the
package. A rename in either place fails here, so the cross-language docs stay one table (C2, C14)."""

import json
from pathlib import Path

import astrada
from astrada import resources

VOCABULARY = json.loads((Path(__file__).resolve().parent.parent / "vocabulary.json").read_text())


def client() -> astrada.Astrada:
    return astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")


def test_the_namespaces_are_the_vocabulary_and_nothing_else():
    c = client()
    public = {name for name, value in vars(c).items()
              if not name.startswith("_") and isinstance(value, (resources._Resource, astrada.client.Sandbox))}
    assert public == set(VOCABULARY["namespaces"])


def test_page_and_list_all():
    page = VOCABULARY["page"]
    assert getattr(astrada, page["class"]) is resources.Page
    assert set(page["fields"]) <= set(resources.Page.__dataclass_fields__)
    for name in VOCABULARY["namespaces"]:
        namespace = getattr(client(), name)
        if hasattr(namespace, "list"):
            assert hasattr(namespace, VOCABULARY["all_items"]), name


def test_errors():
    errors = VOCABULARY["errors"]
    base = getattr(astrada, errors["base"])
    names = list(errors["http"].values()) + errors["transport"] + list(errors["idempotency"].values())
    for name in names:
        assert issubclass(getattr(astrada, name), base), name
        assert name in astrada.__all__, name
    error = astrada.ApiException(status=429, body='{"title": "x"}', headers={"Retry-After": "3"})
    for field in errors["fields"] + [errors["retry_after"]]:
        assert hasattr(error, field), field


def test_webhooks_and_user_agent():
    hooks = VOCABULARY["webhooks"]
    handler_class, method = hooks["dispatch"].split(".")
    assert hasattr(getattr(astrada, handler_class), method)
    assert callable(getattr(astrada, hooks["test_signing"]))
    assert issubclass(getattr(astrada, hooks["type_mismatch"]), astrada.WebhookVerificationError)
    assert client().api_client.user_agent.startswith(VOCABULARY["user_agent_prefix"])


def test_response_headers_are_read_the_python_way():
    entry = VOCABULARY["response_headers"]
    with getattr(astrada, entry["python"])() as response:
        pass
    assert hasattr(response, entry["replayed_flag"])


def test_correlation_names():
    import inspect

    entry = VOCABULARY["correlation"]
    from astrada import _correlation

    assert _correlation.HEADER == entry["header"]
    assert entry["caller_option"] in inspect.signature(client().subaccounts.get).parameters
    error = astrada.ApiException(status=404, headers={"x-amzn-requestid": "r"})
    for field in entry["error_fields"]:
        assert hasattr(error, field), field


def test_enums_are_exported_under_the_vocabulary_names():
    """The "enums" entry (the SDK's enum generator writes it from api-spec's enum table): every type
    is an export of astrada with exactly these members and values; test/test_enums.py checks the
    rest."""
    from astrada import enums

    assert list(VOCABULARY["enums"]) == enums.__all__
    for name, members in VOCABULARY["enums"].items():
        assert name in astrada.__all__, name
        assert {m.name: m.value for m in getattr(astrada, name)} == members, name
