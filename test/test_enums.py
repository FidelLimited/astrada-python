"""The enums in astrada.enums (one class per value set of the API, SDK 3.1.0): every type exported
with exactly its members and values, members usable where strings are expected, unknown values kept
as sent, and EventType in step with the webhook event list.

The expected names and values are vocabulary.json's "enums" entry, which the SDK's enum generator
writes from api-spec's enum table together with astrada/enums.py.
"""

import ast
import enum
import importlib
import inspect
import json
import pkgutil
import re
import textwrap
from pathlib import Path
from typing import Any, Iterator, List, Tuple, Type

import pytest
from pydantic import BaseModel

import astrada
from astrada import enums
from astrada._lenient import lenient

VOCABULARY = json.loads((Path(__file__).resolve().parent.parent / "vocabulary.json").read_text())
TABLE = VOCABULARY["enums"]
UNKNOWN = "sdk_test_unknown_value"
DOCS = Path(__file__).resolve().parent.parent / "docs"


def test_every_type_is_exported_with_exactly_its_members_and_values():
    assert enums.__all__ == list(TABLE)
    for name, members in TABLE.items():
        cls = getattr(astrada, name)
        assert cls is getattr(enums, name), name
        assert name in astrada.__all__, name
        assert issubclass(cls, str) and issubclass(cls, enum.Enum), name
        assert {m.name: m.value for m in cls} == members, name
        assert [m.name for m in cls] == list(members), name  # the table's order


def test_astrada_enums_holds_no_class_outside_the_table():
    classes = {n for n, v in vars(enums).items() if isinstance(v, type) and issubclass(v, enum.Enum)
               and not n.startswith("_")}
    assert classes == set(TABLE)


def test_the_deprecated_message_type_member_stays():
    """CBCK_ADVC is never sent (SHIP-1255) but stays a member, marked deprecated in its docs."""
    assert astrada.MessageType.CBCK_ADVC == "CBCK_ADVC"
    assert "``CBCK_ADVC`` is deprecated" in (astrada.MessageType.__doc__ or "")


def test_the_deprecated_member_stays_valid_on_its_model_field():
    """The field's validator keeps the member too, also once the definition drops the value (the
    generator's copy of the definition gets locked deprecated members back)."""
    from astrada.models.transaction_message import TransactionMessage

    for value in astrada.MessageType:
        assert TransactionMessage.message_type_validate_enum(value.value) == value.value
    assert TransactionMessage.message_type_validate_enum(astrada.MessageType.CBCK_ADVC) == "CBCK_ADVC"


def test_event_type_agrees_with_the_event_list():
    from astrada.webhooks import EVENT_TYPES

    assert sorted(astrada.EventType) == sorted(EVENT_TYPES)
    assert astrada.EventType.TRANSACTION_MATCH_DELETED == "transaction.match.deleted"


def test_names_follow_the_shared_rules():
    """Spot checks of the cross-SDK names (Java's shipped event names, spec-given names)."""
    assert astrada.EventType.CARD_SUBSCRIPTION_CREATED == "cardsubscription.created"
    assert astrada.EventType.BANK_ACCOUNT_STATE_CHANGED == "bankaccount.state_changed"
    assert astrada.CardSubscriptionState.REQ_SCA == "reqSCA"
    assert astrada.CardVerificationType.THREE_DS == "3DS"
    assert astrada.CardCountBand.BAND_25000_PLUS == "25000+"
    assert [m.value for m in astrada.Network] == ["visa", "mastercard", "amex"]
    assert sorted(m.value for m in astrada.NetworkCode) == ["AMEX", "MASTERCARD", "VISA"]
    assert "OPEN_BANKING" in astrada.TransactionNetwork.__members__


@pytest.mark.parametrize("name", list(TABLE))
def test_every_enum_prints_its_value(name):
    member = next(iter(getattr(astrada, name)))
    assert str(member) == member.value
    assert f"{member}" == member.value
    assert f"{member:>40}" == f"{member.value:>40}"


def test_card_subscription_deactivation_reason_prints_its_value_too():
    reason = astrada.CardSubscriptionDeactivationReason.CARD_LOST
    assert (str(reason), f"{reason}", repr(reason)) == (
        "card_lost", "card_lost", "<CardSubscriptionDeactivationReason.CARD_LOST: 'card_lost'>")


def test_members_compare_and_hash_as_their_strings():
    assert astrada.MessageType.AUTH_REQU == "AUTH_REQU" and "AUTH_REQU" == astrada.MessageType.AUTH_REQU
    assert {"AUTH_REQU": 1}[astrada.MessageType.AUTH_REQU] == 1
    assert astrada.MessageType.AUTH_REQU in {"AUTH_REQU"}
    assert json.dumps({"t": astrada.EventType.TRANSACTION_CREATED}) == '{"t": "transaction.created"}'


def test_an_unknown_value_is_refused_outside_a_response_and_kept_inside_one():
    with pytest.raises(ValueError):
        astrada.MessageType("NEW_TYPE")
    with lenient():
        member = astrada.MessageType("NEW_TYPE")
    assert member == "NEW_TYPE" and str(member) == "NEW_TYPE"


def test_a_request_model_takes_members_and_sends_their_values():
    from astrada.sandbox.models.simulate_transaction_request import SimulateTransactionRequest

    request = SimulateTransactionRequest(card_id="3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b",
                                         type=astrada.SimulationTransactionType.AUTHORIZATION,
                                         network=astrada.NetworkCode.VISA)
    assert request.to_dict()["type"] == "authorization" and request.to_dict()["network"] == "VISA"
    assert json.loads(request.to_json())["type"] == "authorization"
    update = astrada.CardSubscriptionUpdateParams(
        state=astrada.CardSubscriptionState.DEACTIVATED,
        deactivation_reason=astrada.CardSubscriptionDeactivationReason.CARD_LOST)
    assert update.to_json_dict() == {"state": "deactivated", "deactivationReason": "card_lost"}
    params = astrada.WebhookCreateParams.from_dict({
        "url": "https://example.com/hook", "subaccountId": "3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b",
        "eventTypes": [astrada.EventType.TRANSACTION_CREATED, astrada.EventType.TRANSACTION_UPDATED]})
    assert params is not None
    assert json.loads(params.to_json())["eventTypes"] == ["transaction.created", "transaction.updated"]


def test_a_response_field_compares_with_a_member():
    with lenient():
        message = astrada.TransactionMessage.from_dict({"messageType": "AUTH_REQU"})
    assert message is not None and message.message_type == astrada.MessageType.AUTH_REQU


def _sample(model: Type[BaseModel]) -> Any:
    """The model's sample body from its docs page (the SDK's docs example step writes it)."""
    package = model.__module__.split(".")[1]
    folder = DOCS / package if package in ("banking", "sandbox") else DOCS
    found = re.search(r"^body = (.*?)\n# Read a ", (folder / (model.__name__ + ".md")).read_text(), re.M | re.S)
    assert found, model.__name__
    return ast.literal_eval(found.group(1))


def _enum_fields() -> Iterator[Tuple[Type[BaseModel], str, str, bool]]:
    """(model, field, alias, is a list) for every enum field of every generated model."""
    for package in ("astrada.models", "astrada.banking.models", "astrada.sandbox.models"):
        for info in pkgutil.iter_modules(importlib.import_module(package).__path__):
            module = importlib.import_module("%s.%s" % (package, info.name))
            for value in vars(module).values():
                if not (isinstance(value, type) and issubclass(value, BaseModel)
                        and value.__module__ == module.__name__):
                    continue
                for decorator in value.__pydantic_decorators__.field_validators.values():
                    if decorator.cls_var_name.endswith("_validate_enum"):
                        for field in decorator.info.fields:
                            alias = value.model_fields[field].alias or field
                            is_list = "List[" in str(value.model_fields[field].annotation)
                            yield value, field, alias, is_list


ENUM_FIELDS: List[Tuple[Type[BaseModel], str, str, bool]] = list(_enum_fields())


def test_the_round_trip_covers_every_enum_field():
    assert len(ENUM_FIELDS) >= 170


@pytest.mark.parametrize("model, field, alias, is_list", ENUM_FIELDS,
                         ids=["%s.%s" % (m.__name__, f) for m, f, _, _ in ENUM_FIELDS])
def test_an_unknown_value_round_trips_through_every_enum_field(model, field, alias, is_list):
    """A response with a value newer than this SDK for the field parses, keeps the text and writes
    it back unchanged (the model's docs sample, with the one field changed)."""
    sent: Any = [UNKNOWN] if is_list else UNKNOWN
    body = _sample(model)
    body[alias] = sent
    with lenient():
        parsed = model.from_dict(body)  # type: ignore[attr-defined]
    assert parsed is not None
    assert getattr(parsed, field) == sent
    assert parsed.to_dict()[alias] == sent
    assert json.loads(parsed.to_json())[alias] == sent


COMPAT = VOCABULARY["compat_enums"]
COMPAT_FIELDS = [key for key in COMPAT if not key.startswith("parameter ")]


def _model_field(key: str) -> Tuple[Type[BaseModel], str]:
    model_name, prop = key.split(".")
    model = getattr(astrada, model_name)
    field = next(name for name, info in model.model_fields.items() if (info.alias or name) == prop)
    return model, field


def _released_values(model: Type[BaseModel], field: str) -> List[str]:
    source = inspect.getsource(getattr(model, field + "_validate_enum"))
    call = next(node for node in ast.walk(ast.parse(textwrap.dedent(source)))
                if isinstance(node, ast.Call) and ast.unparse(node.func) == "set")
    return [element.value for element in call.args[0].elts]  # type: ignore[attr-defined]


def test_the_compat_list_is_the_released_country_fields():
    """The API opened the country fields to plain strings; 3.x keeps their released enums."""
    assert len(COMPAT) == 11 and "parameter country" in COMPAT and "Card.country" in COMPAT


@pytest.mark.parametrize("key", COMPAT_FIELDS)
def test_each_opened_field_keeps_its_released_enum_deprecated(key):
    model, field = _model_field(key)
    validator = getattr(model, field + "_validate_enum")
    assert (validator.__doc__ or "").startswith("Deprecated: " + COMPAT[key]["deprecated"] + "\n")
    assert COMPAT[key]["deprecated"] == ("The API takes any value here now; this enum keeps the values"
                                         " the SDK released, until the next major version.")
    assert _released_values(model, field) == COMPAT[key]["values"]
    assert (model, field) in [(m, f) for m, f, _, _ in ENUM_FIELDS]  # so the round trip covers it


@pytest.mark.parametrize("key", COMPAT_FIELDS)
def test_an_opened_field_takes_any_value_in_a_request(key):
    """The API takes any value now, so the released list no longer refuses one (outside lenient)."""
    model, field = _model_field(key)
    is_list = "List[" in str(model.model_fields[field].annotation)
    body = _sample(model)
    body[model.model_fields[field].alias or field] = ["XYZ"] if is_list else "XYZ"
    parsed = model.from_dict(body)  # type: ignore[attr-defined]
    assert getattr(parsed, field) == (["XYZ"] if is_list else "XYZ")
