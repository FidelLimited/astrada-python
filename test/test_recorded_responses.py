"""Real API responses (recorded from sandbox on 2026-11-28, scrubbed; api-spec test/recorded/) go
through the same parsing a call does: the client's deserializer, inside the lenient context it uses
for responses.

Why: the other tests run against a stand-in built from the API definition, so a server that
disagrees with the definition passes them. GET /transaction-messages/{id} sent `_links.self` as a
bare string, and 2.0.1 failed on every call."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

import astrada
from astrada._lenient import lenient
from astrada.testing import MockAstrada

RECORDED = Path(__file__).resolve().parent / "recorded"

# Recording -> (which API client parses it, the response type the generated method asks for).
TYPES = {
    "GET_subaccounts.200.json": ("main", "SubaccountList"),
    "GET_subaccounts_id.200.json": ("main", "Subaccount"),
    "GET_card-subscriptions.200.json": ("main", "CardSubscriptionList"),
    "GET_cards_id.200.json": ("main", "Card"),
    "POST_webhooks.201.json": ("main", "WebhookCreateResult"),
    "GET_webhooks.200.json": ("main", "WebhookList"),
    "GET_webhooks_id.200.json": ("main", "Webhook"),
    "POST_enrollment-links.201.json": ("main", "EnrollmentLinkCreateResult"),
    "GET_enrollment-links_id.200.json": ("main", "EnrollmentLinkDetail"),
    "POST_enrollment-links_id_revoke.200.json": ("main", "EnrollmentLink"),
    "GET_transactions.200.json": ("main", "TransactionList"),
    "GET_transactions_id.200.json": ("main", "Transaction"),
    "GET_transaction-messages_id.200.json": ("main", "TransactionMessage"),
    "POST_simulate_transactions.202.json": ("sandbox", "SimulateTransactionAccepted"),
    "GET_bank-links.200.json": ("banking", "BankLinkList"),
}


@pytest.fixture(scope="module")
def client():
    return astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c")


def recorded(name):
    return json.loads((RECORDED / name).read_text())


def deserialize(client, name):
    which, response_type = TYPES[name]
    api_client = {
        "main": client.api_client,
        "sandbox": client.sandbox_api_client,
        "banking": client.banking_api_client,
    }[which]
    body = json.dumps(recorded(name)["body"])
    return api_client.deserialize(body, response_type, "application/hal+json")


def parse(client, name):
    with lenient():
        return deserialize(client, name)


def test_every_success_recording_has_a_type():
    recordings = {p.name: json.loads(p.read_text()) for p in RECORDED.glob("*.json")}
    successes = {name for name, r in recordings.items()
                 if r["status"] < 300 and r["body"] is not None}
    assert successes == set(TYPES), successes ^ set(TYPES)


@pytest.mark.parametrize("name", sorted(TYPES))
def test_recorded_response_parses(client, name):
    model = parse(client, name)
    assert model is not None
    json.dumps(model.to_json_dict())  # every value is JSON-ready


def test_transaction_message_bare_self_link(client):
    message = parse(client, "GET_transaction-messages_id.200.json")
    assert message.links.var_self.href.startswith("/transaction-messages/")


def test_bare_self_link_fails_outside_lenient(client):
    # The bare-string link is read only while a response is parsed; a request (or any other use)
    # still rejects it. This fails if the _lenient_active() guard is dropped from the template.
    with pytest.raises(ValidationError, match="valid dictionary or instance of Link"):
        deserialize(client, "GET_transaction-messages_id.200.json")


def test_webhook_list_items(client):
    assert parse(client, "GET_webhooks.200.json").embedded.items


@pytest.mark.parametrize(
    "name, detail, errors",
    [
        ("POST_webhooks.400.json", "Request parameters are invalid",
         [("/url", "Must be a valid URL")]),
        ("GET_subaccounts_id.404.json", "Subaccount with the given ID was not found.", []),
    ],
)
def test_recorded_error_responses(name, detail, errors):
    recording = recorded(name)
    error = astrada.ApiException(status=recording["status"], body=json.dumps(recording["body"]))
    assert error.status == recording["status"]
    assert error.title == recording["body"]["title"]
    assert error.detail == detail
    assert [(e["instance"], e["detail"]) for e in error.items] == errors


def test_errors_carry_code_from_error_code():
    # No committed recording carries errorCode yet, so this body is made up.
    body = json.dumps({"title": "Conflict", "errorCode": "CARD_ENROLLMENT_OFF"})
    error = astrada.ApiException(status=409, reason="Conflict", body=body)
    assert error.code == "CARD_ENROLLMENT_OFF"


def test_environment_constants_are_accepted():
    credentials = {"account_id": "a", "client_id": "b", "client_secret": "c"}
    sandbox = astrada.Astrada(environment=astrada.Environment.SANDBOX, **credentials)
    production = astrada.Astrada(environment=astrada.Environment.PRODUCTION, **credentials)
    assert sandbox.environment == "sandbox"
    assert production.environment == "production"


# A response that does not match the models raises ResponseValidationError (an ApiException)
# naming the field, with the raw body kept; never a bare pydantic error.

MESSAGE_ID = "3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b"
SUBACCOUNT_ID = "2f8a3c1e-5b6d-4e7f-8a9b-0c1d2e3f4a5b"


def test_an_unexpected_self_link_shape_raises_response_validation_error():
    body = recorded("GET_transaction-messages_id.200.json")["body"]
    body["_links"]["self"] = 12345
    with MockAstrada() as mock:
        mock.respond("get_transaction_message", body=body)
        with pytest.raises(astrada.ApiException) as raised:
            mock.client.transaction_messages.api.get_transaction_message(MESSAGE_ID)
    error = raised.value
    assert isinstance(error, astrada.ResponseValidationError)
    assert not isinstance(error, ValidationError)
    assert isinstance(error.__cause__, ValidationError)
    assert error.status == 200
    assert error.field == "_links.self"
    assert "valid dictionary" in error.problem
    assert json.loads(error.body) == body
    assert "_links.self" in str(error)
    assert "/transaction-messages/%s" % MESSAGE_ID in str(error)


def test_a_self_link_without_href_reads_as_none_and_strict_names_the_nested_field():
    """A required field left out is read as None (the rule of the three SDKs); a strict client
    raises and names its full path."""
    body = recorded("GET_transaction-messages_id.200.json")["body"]
    body["_links"]["self"] = {"rel": "self"}
    with MockAstrada() as mock:
        mock.respond("get_transaction_message", body=body)
        message = mock.client.transaction_messages.get(MESSAGE_ID)
        assert message.links.var_self.href is None
    strict = astrada.Astrada(environment="sandbox", account_id="a", client_id="b", client_secret="c",
                             strict=True)
    with MockAstrada(strict) as mock:
        mock.respond("get_transaction_message", body=body)
        with pytest.raises(astrada.ResponseValidationError) as raised:
            mock.client.transaction_messages.get(MESSAGE_ID)
    assert raised.value.field == "_links.self.href"


def test_a_non_uuid_id_raises_response_validation_error():
    body = recorded("GET_subaccounts_id.200.json")["body"]
    body["id"] = "sub_12345"
    with MockAstrada() as mock:
        mock.respond("get_subaccount", body=body)
        with pytest.raises(astrada.ResponseValidationError) as raised:
            mock.client.subaccounts.api.get_subaccount(SUBACCOUNT_ID)
    error = raised.value
    assert error.field == "id"
    assert "UUID" in error.problem
    assert "sub_12345" in error.body
    assert str(error).startswith("(200) The response from ")


def test_a_non_uuid_id_in_a_list_item_names_its_index():
    body = recorded("GET_subaccounts.200.json")["body"]
    items = body["_embedded"]["subaccounts"]
    assert items, "the recording has no subaccounts"
    items[-1]["id"] = "not-a-uuid"
    with MockAstrada() as mock:
        mock.respond("list_subaccounts", body=body)
        with pytest.raises(astrada.ResponseValidationError) as raised:
            mock.client.subaccounts.api.list_subaccounts()
    assert raised.value.field == "_embedded.subaccounts[%d].id" % (len(items) - 1)


def test_a_body_of_the_wrong_shape_has_an_empty_field():
    with MockAstrada() as mock:
        mock.respond("get_subaccount", body=["not", "an", "object"])
        with pytest.raises(astrada.ResponseValidationError) as raised:
            mock.client.subaccounts.api.get_subaccount(SUBACCOUNT_ID)
    assert raised.value.field == ""
    assert raised.value.body == '["not", "an", "object"]'


def test_an_error_answer_that_does_not_match_its_model_keeps_its_own_exception():
    with MockAstrada() as mock:
        mock.respond("get_subaccount", status=404, body={"title": 7, "detail": ["x"]})
        with pytest.raises(astrada.NotFoundError) as raised:
            mock.client.subaccounts.api.get_subaccount(SUBACCOUNT_ID)
    assert not isinstance(raised.value, astrada.ResponseValidationError)


def test_response_validation_error_is_exported_by_every_package():
    import astrada.banking
    import astrada.sandbox

    assert astrada.banking.ResponseValidationError is astrada.ResponseValidationError
    assert astrada.sandbox.ResponseValidationError is astrada.ResponseValidationError
    assert issubclass(astrada.ResponseValidationError, astrada.ApiException)


# Unknown fields (README "Errors"): kept in additional_properties, except in the objects the
# definition closes, which drop them. Never refused.


def test_an_unknown_field_is_kept_in_additional_properties(client):
    body = recorded("GET_subaccounts_id.200.json")["body"]
    body["fieldFromALaterVersion"] = {"a": 1}
    body["configurations"]["VISA"]["fieldFromALaterVersion"] = 2
    with lenient():
        subaccount = client.api_client.deserialize(
            json.dumps(body), "Subaccount", "application/hal+json")
    assert subaccount.additional_properties["fieldFromALaterVersion"] == {"a": 1}
    assert subaccount.to_dict()["fieldFromALaterVersion"] == {"a": 1}
    # A subaccount's configurations are closed in the definition: the unknown field is dropped.
    assert "fieldFromALaterVersion" not in subaccount.to_dict()["configurations"]["VISA"]


# to_dict keeps Python values (UUID, datetime); to_json_dict is what json.dumps can write.


def test_to_dict_keeps_python_values_and_to_json_dict_is_json_ready(client):
    import datetime
    import uuid

    message = parse(client, "GET_transaction-messages_id.200.json")
    as_dict = message.to_dict()
    assert isinstance(as_dict["id"], uuid.UUID)
    assert isinstance(as_dict["createdDateTime"], datetime.datetime)
    with pytest.raises(TypeError):
        json.dumps(as_dict)
    as_json = message.to_json_dict()
    assert as_json["id"] == str(message.id)
    assert json.loads(json.dumps(as_json)) == as_json
    assert json.loads(message.to_json()) == as_json


def test_a_bare_string_self_link_reads_in_strict_mode():
    """The real GET /transaction-messages/{id} answer sends _links.self as a bare string."""
    import json as _json

    import astrada
    from astrada.testing import MockAstrada

    body = _json.loads((RECORDED / "GET_transaction-messages_id.200.json").read_text())["body"]
    assert isinstance(body["_links"]["self"], str)
    client = astrada.Astrada(environment="sandbox", access_token="t", strict=True)
    with MockAstrada(client) as mock:
        mock.respond("get_transaction_message", body=body)
        message = mock.client.transaction_messages.get(body["id"])
    assert str(message.id) == body["id"]
