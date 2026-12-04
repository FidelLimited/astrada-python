"""The generated methods keep their positional parameters when the definition adds a header.

openapi-generator puts an optional header parameter before an optional body, so api-spec's optional
Idempotency-Key on POST /subaccounts moved create_subaccount's body from position 0 to 1, and a call
that passed the body by position broke. The SDK's generator templates make every header and cookie
parameter keyword-only, after the generator's own options. These tests read the operations from the
definitions the SDK was generated from (test/standin), so they hold for whichever operations declare
a header.
"""

import importlib
import inspect
import json
import pkgutil
import re
from pathlib import Path
from typing import Any, Dict, Iterator, List, Tuple

import pytest

import astrada
from astrada import _idempotent_routes
from standin.server import ACCOUNT_ID, CLIENT_ID, CLIENT_SECRET

STANDIN = Path(__file__).resolve().parent / "standin"
PACKAGES = {"openapi-main.json": "astrada.api", "openapi-banking.json": "astrada.banking.api",
            "openapi-sandbox.json": "astrada.sandbox.api"}
VARIANTS = ("", "_with_http_info", "_without_preload_content")
OPTIONS = ["_request_timeout", "_request_auth", "_content_type", "_headers", "_host_index"]


def _snake(name: str) -> str:
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).replace("-", "_").lower()


def _methods(package: str) -> Dict[str, Any]:
    """Generated method name: function, over every API class of the package."""
    found: Dict[str, Any] = {}
    module = importlib.import_module(package)
    for info in pkgutil.iter_modules(module.__path__):
        sub = importlib.import_module("%s.%s" % (package, info.name))
        for _, cls in inspect.getmembers(sub, inspect.isclass):
            if cls.__module__ == sub.__name__ and cls.__name__.endswith("Api"):
                for name, fn in inspect.getmembers(cls, inspect.isfunction):
                    found[name] = fn
    return found


MISSED: List[str] = []
"""Operations with a header or cookie parameter whose generated method was not found by name."""


def _operations() -> Iterator[Tuple[str, str, List[str], Any]]:
    """(file, operationId, header and cookie parameter names, method) of every operation."""
    for file, package in PACKAGES.items():
        spec = json.loads((STANDIN / file).read_text(encoding="utf-8"))
        shared = spec.get("components", {}).get("parameters", {})
        methods = _methods(package)
        for item in spec["paths"].values():
            for verb, op in item.items():
                if not isinstance(op, dict) or "operationId" not in op:
                    continue
                params = []
                for p in item.get("parameters", []) + op.get("parameters", []):
                    if "$ref" in p:
                        p = shared[p["$ref"].rsplit("/", 1)[1]]
                    params.append(p)
                headers = [_snake(p["name"]) for p in params if p.get("in") in ("header", "cookie")]
                name = _snake(op["operationId"])
                if name in methods:
                    yield file, op["operationId"], headers, methods
                elif headers:
                    MISSED.append("%s:%s" % (file, op["operationId"]))


OPERATIONS = list(_operations())


def test_the_operations_were_found():
    assert len(OPERATIONS) > 50
    assert any(op == "CreateSubaccount" for _, op, _, _ in OPERATIONS)
    # An operation that declares a header must not drop out because its method name was not worked
    # out (an operationId the snake-case rule above reads differently from the generator).
    assert MISSED == []


@pytest.mark.parametrize("file,operation,headers,methods", OPERATIONS,
                         ids=["%s:%s" % (f, o) for f, o, _, _ in OPERATIONS])
def test_header_parameters_are_keyword_only_after_the_options(file, operation, headers, methods):
    for variant in VARIANTS:
        fn = methods[_snake(operation) + variant]
        params = list(inspect.signature(fn).parameters.values())[1:]  # self
        keyword_only = [p.name for p in params if p.kind is inspect.Parameter.KEYWORD_ONLY]
        positional = [p.name for p in params if p.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD]
        # Every header or cookie parameter, and nothing else, is keyword-only.
        assert sorted(keyword_only) == sorted(headers), (fn.__name__, keyword_only, headers)
        # The generator's own options close the positional list, in their released order.
        assert positional[-len(OPTIONS):] == OPTIONS, (fn.__name__, positional)


def _client(standin):
    return astrada.Astrada(account_id=ACCOUNT_ID, client_id=CLIENT_ID, client_secret=CLIENT_SECRET,
                           environment="sandbox", base_url=standin.url)


def _params():
    return astrada.SubaccountCreateParams.from_dict({"name": "positional", "configurations": {}})


def test_create_subaccount_takes_its_body_by_position(standin):
    """The 3.x call shape: the body as the first argument of every form of the method."""
    client = _client(standin)
    api = client.subaccounts.api
    for variant in VARIANTS:
        first = list(inspect.signature(getattr(type(api), "create_subaccount" + variant)).parameters)[1]
        assert first == "subaccount_create_params", variant
    created = api.create_subaccount(_params())
    assert isinstance(created, astrada.Subaccount)
    response = api.create_subaccount_with_http_info(_params())
    assert response.status_code == 201 and isinstance(response.data, astrada.Subaccount)
    raw = api.create_subaccount_without_preload_content(_params())
    assert raw.status == 201
    posts = [c for c in standin.state.log if c["path"] == "/subaccounts" and c["method"] == "POST"]
    assert len(posts) == 3


def test_create_subaccount_still_takes_the_key_by_name_and_through_headers(standin, monkeypatch):
    """The idempotency layer (astrada/_idempotency.py) sends the key in ``_headers``; the 3.0
    namespace methods take ``idempotency_key=``. Both reach the API on a create that declares it."""
    monkeypatch.setattr(_idempotent_routes, "IDEMPOTENT_ROUTES",
                        {"astrada": [("POST", re.compile(r"^/subaccounts$"))], "astrada.banking": []})
    client = _client(standin)
    client.subaccounts.api.create_subaccount(_params(), _headers={"Idempotency-Key": "by-headers"})
    client.subaccounts.create(_params(), idempotency_key="by-namespace")
    client.subaccounts.api.create_subaccount(_params())
    keys = [c["idempotencyKey"] for c in standin.state.log if c["path"] == "/subaccounts" and c["method"] == "POST"]
    assert keys[:2] == ["by-headers", "by-namespace"]
    assert keys[2]  # a generated key


def test_create_subaccount_takes_the_key_as_its_own_keyword(standin):
    client = _client(standin)
    if "idempotency_key" not in inspect.signature(type(client.subaccounts.api).create_subaccount).parameters:
        pytest.skip("this SDK's definition declares no Idempotency-Key header on POST /subaccounts")
    client.subaccounts.api.create_subaccount(_params(), idempotency_key="by-name")
    assert standin.state.log[-1]["idempotencyKey"] == "by-name"
