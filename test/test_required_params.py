"""Every operation's required parameters are required by its 3.0 method and checked before anything
is sent (Peter, 2026-12-01: "Shouldn't the SDKs enforce required params?"). The same rules as the
TypeScript SDK (#167): path parameters (missing or empty), required query parameters, a required
body, and the body's required top-level fields; for a oneOf body with a discriminator, the
discriminator first, then that variant's fields.

Walks the API definitions (test/standin): for each operation a 3.0 method calls (the namespaces and
``client.sandbox``), it builds a valid call, then drops each required parameter in turn. Every such
call must fail locally with an error naming what is missing, and the stand-in API must see no
request. A local error carries no request or correlation id (nothing was sent).
"""

import copy
import inspect
import re
from typing import Any, Callable, Dict, List, Tuple

import pytest

import astrada
from astrada import client as client_module
from astrada import resources
from astrada.sandbox._services import Services as SandboxServices
from standin.server import Spec, _load

SPECS = {name: Spec(_load(name)) for name in (
    "openapi-main.json", "openapi-banking.json", "openapi-sandbox.json")}

OVERRIDES = {
    # Values the definition's sampler cannot make valid (patterns it does not follow).
    "bin": "41111111",  # 8 digits: valid for the BIN lookup (6 to 11) and bulk confirmations (8)
    "bin6": "411111",
    "textVersionId": "bank-link-consent:terms@v1",
    "textHash": "sha256:" + "0" * 64,
    "sdkVersion": "unified-sdk@v2.0.0",
    "countryCode": "USA",
    "language": "en",
    "mcc": "5734",
    "country": "USA",
}
BODY_REQUIRED = {"create_subaccount"}
"""Bodies the API requires that the definition does not mark yet (finding E16), as in TS."""

BY_METHOD = {
    # networkReference follows each file kind's own pattern.
    "simulate_bulk_feed_file_gl": {"networkReference": "R123456"},
    "simulate_bulk_feed_file_vbds": {"networkReference": "1_123_45_6789"},
    "simulate_bulk_feed_file_vcf": {"networkReference": "1_123_45"},
}


def snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).replace("-", "_").lower()


def with_overrides(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: OVERRIDES[k] if k in OVERRIDES else with_overrides(v) for k, v in value.items()}
    if isinstance(value, list):
        return [with_overrides(v) for v in value]
    return value


def find_operation(op_name: str, sandbox: bool) -> Tuple[Spec, Dict[str, Any], Dict[str, Any]]:
    names = ["openapi-sandbox.json"] if sandbox else ["openapi-main.json", "openapi-banking.json"]
    for name in names:
        spec = SPECS[name]
        for item in spec.document["paths"].values():
            for op in item.values():
                if isinstance(op, dict) and snake(op.get("operationId", "")) == op_name:
                    return spec, op, item
    raise LookupError(op_name)


def methods() -> List[Tuple[str, str, str, bool]]:
    """(namespace, method, generated operation, sandbox?) for every 3.0 method that calls one."""
    found = []
    namespaces = {**resources.NAMESPACES, **resources.BANKING_NAMESPACES}
    for attribute, (namespace, _api) in namespaces.items():
        for name, function in vars(namespace).items():
            if not name.startswith("_") and callable(function) and name != "list_all":
                called = re.findall(r"self\._api\.([a-z_0-9]+)\(", inspect.getsource(function))
                if called:
                    found.append((attribute, name, called[0], False))
    for name, function in vars(client_module.Sandbox).items():
        if not name.startswith("_") and callable(function):
            called = re.findall(r"super\(\)\.([a-z_0-9]+)\(", inspect.getsource(function))
            if called:
                found.append(("sandbox", name, called[0], True))
    return sorted(found)


Drop = Tuple[str, Callable[[Dict[str, Any]], Dict[str, Any]], str]


def body_drops(spec: Spec, schema: Any) -> List[Drop]:
    """The drops of a body's required top-level fields; for a oneOf with a discriminator, the
    discriminator, then each variant's fields with the discriminator set."""
    resolved = spec.resolve(schema)

    def required_of(s: Any) -> List[str]:
        s = spec.resolve(s)
        names = set(s.get("required", []))
        for part in s.get("allOf", []):
            names |= set(spec.resolve(part).get("required", []))
        return sorted(names)

    drops: List[Drop] = []
    if "oneOf" in resolved:
        discriminator = (resolved.get("discriminator") or {}).get("propertyName")
        if not discriminator:
            # No discriminator: the body needs every required field of at least one variant (the
            # TS and Java rule). Drop each variant's required fields; the error names them all.
            every = {f for variant in resolved["oneOf"] for f in required_of(variant)}
            first = sorted(required_of(resolved["oneOf"][0]))[0]
            drops.append(("params=without every variant's fields", lambda k, e=every: dict(
                k, params={x: y for x, y in k["params"].items() if x not in e}), first))
            return drops
        drops.append((discriminator, lambda k, d=discriminator: dict(
            k, params={f: v for f, v in k["params"].items() if f != d}), discriminator))
        for value, ref in sorted(resolved["discriminator"]["mapping"].items()):
            variant_body = with_overrides(spec.sample({"$ref": ref}))
            variant_body[discriminator] = value
            for field in required_of({"$ref": ref}):
                if field != discriminator:
                    drops.append(("%s[%s=%s]" % (field, discriminator, value),
                                  lambda k, b=variant_body, f=field: dict(
                                      k, params={x: y for x, y in b.items() if x != f}), field))
        return drops
    for field in required_of(schema):
        drops.append((field, lambda k, f=field: dict(
            k, params={x: y for x, y in k["params"].items() if x != f}), field))
    return drops


def case(namespace: str, method: str, op_name: str, sandbox: bool) -> Dict[str, Any]:
    spec, op, item = find_operation(op_name, sandbox)
    owner = client_module.Sandbox if sandbox else {
        **resources.NAMESPACES, **resources.BANKING_NAMESPACES}[namespace][0]
    signature = inspect.signature(getattr(owner, method))
    kwargs: Dict[str, Any] = {}
    drops: List[Drop] = []
    not_taken = []
    for parameter in list(item.get("parameters", [])) + list(op.get("parameters", [])):
        parameter = spec.resolve(parameter)
        where = parameter.get("in")
        if where == "path" or (where == "query" and parameter.get("required")):
            name = snake(parameter["name"])
            if name not in signature.parameters:
                not_taken.append(name)
                continue
            kwargs[name] = OVERRIDES.get(name, spec.sample(parameter.get("schema", {})))
            drops.append((name, lambda k, n=name: {x: y for x, y in k.items() if x != n}, name))
            drops.append((name + "=None", lambda k, n=name: dict(k, **{n: None}), name))
            if where == "path":
                drops.append((name + "=''", lambda k, n=name: dict(k, **{n: ""}), name))
    request = spec.resolve(op.get("requestBody") or {})
    if request.get("required") or (request and op_name in BODY_REQUIRED):
        schema = request["content"]["application/json"]["schema"]
        kwargs["params"] = with_overrides(spec.sample(schema))
        if isinstance(kwargs["params"], dict):
            kwargs["params"].update(BY_METHOD.get(method, {}))
        drops.append(("params", lambda k: {x: y for x, y in k.items() if x != "params"}, "params"))
        drops.append(("params=None", lambda k: dict(k, params=None), "params"))
        if isinstance(kwargs["params"], dict):
            drops.extend(body_drops(spec, schema))
    return {"namespace": namespace, "method": method, "kwargs": kwargs, "drops": drops,
            "not_taken": not_taken, "operation": op_name}


CASES = [case(*found) for found in methods()]


def counted(c: Dict[str, Any]) -> int:
    """Required parameters as the TypeScript walk counts them: each path parameter, required query
    parameter, required body, body field and discriminator once, and for a oneOf the first
    variant's fields (this walk checks every variant's)."""
    labels = [label for label, _, _ in c["drops"]]
    names = {re.sub(r"=.*$", "", label) for label in labels if "[" not in label}
    variants = [label for label in labels if "[" in label]
    if variants:
        first = variants[0].split("[", 1)[1]
        names |= {label for label in variants if label.split("[", 1)[1] == first}
    return len(names)


def test_the_walk_covers_every_operation():
    with_required = [c for c in CASES if c["drops"]]
    total = sum(counted(c) for c in CASES)
    print("\n%d operations, %d with required parameters, %d required parameters"
          % (len(CASES), len(with_required), total))
    assert len(CASES) == 71
    assert (len(with_required), total) == (62, 119)  # the TypeScript SDK's walk (#167) counts the same


def requests_sent(standin) -> int:
    return len([c for c in standin.state.log if not c["path"].endswith("/token")
                and not c["path"].startswith("/_standin")])


def call(client: Any, c: Dict[str, Any], kwargs: Dict[str, Any]) -> Any:
    return getattr(getattr(client, c["namespace"]), c["method"])(**kwargs)


@pytest.mark.parametrize("c", CASES, ids=["%s.%s" % (c["namespace"], c["method"]) for c in CASES])
def test_each_required_parameter_is_required_and_checked_before_sending(standin_env, c):
    assert c["not_taken"] == [], "%s.%s does not take %s" % (c["namespace"], c["method"], c["not_taken"])
    client = astrada.Astrada(environment="sandbox", retries=0)
    client.subaccounts.list(limit=1)  # logged in, so a dropped parameter could only cost the call
    try:  # the whole call is valid: only the dropped parameter can fail it below
        call(client, c, copy.deepcopy(c["kwargs"]))
    except astrada.ApiException:
        pass  # an answer from the stand-in API (a 404 or 403) is not a local check
    before = requests_sent(standin_env)
    for label, drop, name in c["drops"]:
        with pytest.raises((TypeError, astrada.ApiValueError), match=re.escape(name)) as raised:
            call(client, c, drop(copy.deepcopy(c["kwargs"])))
        if isinstance(raised.value, astrada.ApiValueError):
            assert "Request id" not in str(raised.value), label  # nothing was sent
    assert requests_sent(standin_env) == before, "a call without a required parameter was sent"


@pytest.mark.parametrize("c", CASES, ids=["%s.%s" % (c["namespace"], c["method"]) for c in CASES])
def test_each_method_passes_its_arguments_to_the_generated_operation_by_name(monkeypatch, c):
    """A generated method's positional order follows the definition's parameters, so it moves when
    the definition adds one: api-spec #714 put an optional Idempotency-Key header before
    create_subaccount's optional body, and a body passed by position became the key. Every 3.0
    method passes its arguments to the generated one by name, so a new parameter cannot shift them."""
    client = astrada.Astrada(environment="sandbox", access_token="t")
    sandbox = c["namespace"] == "sandbox"
    owner = SandboxServices if sandbox else type(getattr(client, c["namespace"])._api)
    names = set(inspect.signature(getattr(owner, c["operation"])).parameters)
    seen: List[Tuple[Any, Dict[str, Any]]] = []
    monkeypatch.setattr(owner, c["operation"], lambda self, *args, **kwargs: seen.append((args, kwargs)))
    try:
        call(client, c, copy.deepcopy(c["kwargs"]))
    except Exception:
        pass  # the stand-in above answers None, which some methods cannot read; only the call counts
    assert len(seen) == 1
    args, kwargs = seen[0]
    assert args == (), "%s.%s passes %d argument(s) by position" % (c["namespace"], c["method"], len(args))
    assert set(kwargs) <= names, sorted(set(kwargs) - names)
