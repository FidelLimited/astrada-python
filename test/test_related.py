"""astrada.message_ids, client.transactions.messages, astrada.expanded and the transaction webhook's
event.messages, against the SDK's own mock (astrada.testing.MockAstrada) and recorded responses."""

import base64
import copy
import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

import pytest

import astrada
from astrada.testing import MockAstrada, MockCall

RECORDED = Path(__file__).resolve().parent / "recorded"
# A made-up test secret (the one the SDK's other tests use).
SECRET = "whsec_" + base64.b64encode(b"standin webhook secret, 32 bytes").decode()

M1, M2, M3 = ("00000000-0000-4000-8000-0000000000d%d" % n for n in (1, 2, 3))


def recorded(name: str) -> Any:
    return copy.deepcopy(json.loads((RECORDED / name).read_text(encoding="utf-8"))["body"])


def transaction_body(links: List[Any]) -> Dict[str, Any]:
    body = recorded("GET_transactions_id.200.json")
    body.pop("_embedded", None)
    body["_links"]["messages"] = links
    return body


def transaction(links: List[Any]) -> astrada.Transaction:
    read = astrada.Transaction.from_dict(transaction_body(links))
    assert read is not None
    return read


# ---------------------------------------------------------------------------------------------
# message_ids


def test_message_ids_reads_full_urls_bare_paths_and_bare_strings_in_link_order() -> None:
    body = transaction_body([
        {"href": "https://api.astrada.co/transaction-messages/%s?view=full" % M2},
        {"href": "/transaction-messages/%s" % M1},
        "/transaction-messages/%s/" % M3,  # a bare string: a response reads it as the href
    ])
    with MockAstrada() as mock:
        mock.respond("get_transaction", body)
        t = mock.client.transactions.get(body["id"])
    assert astrada.message_ids(t) == [M2, M1, M3]
    assert astrada.message_ids(body) == [M2, M1, M3]


def test_message_ids_skips_a_link_with_no_id() -> None:
    t = transaction([{"href": ""}, {"href": "/"}, {"href": "https://api.astrada.co"},
                     {"href": "/transaction-messages/%s" % M1}])
    assert astrada.message_ids(t) == [M1]


def test_message_ids_ignores_a_trailing_slash_and_percent_decodes() -> None:
    body = transaction_body([
        "/transaction-messages/m-1/",
        {"href": "https://api.astrada.co/transaction-messages/m-2/?view=full"},
        "/transaction-messages/m%203",
        "/transaction-messages/",  # ends at the collection: no id
        "https://api.astrada.co/transaction-messages//",
    ])
    assert astrada.message_ids(body) == ["m-1", "m-2", "m 3"]


def test_message_ids_takes_the_json_and_a_webhook_payload() -> None:
    body = transaction_body([{"href": "/transaction-messages/%s" % M1}, "/transaction-messages/%s" % M2])
    assert astrada.message_ids(body) == [M1, M2]
    assert astrada.message_ids({"_links": {}}) == []
    assert astrada.message_ids({}) == []
    payload = astrada.TransactionWebhookPayload.from_dict(dict(body, supersededMessageIds=[]))
    assert payload is not None
    assert astrada.message_ids(payload) == [M1, M2]


def test_message_ids_of_a_transaction_without_messages_is_empty() -> None:
    assert astrada.message_ids(transaction([])) == []


# ---------------------------------------------------------------------------------------------
# client.transactions.messages


def messages_mock(created: Mapping[str, Optional[str]], fail: Optional[str] = None) -> MockAstrada:
    mock = MockAstrada()

    def answer(call: MockCall) -> Any:
        message_id = call.path.rsplit("/", 1)[1]
        if message_id == fail:
            return 404, {"type": "about:blank", "title": "Not Found", "status": 404}
        body = dict(recorded("GET_transaction-messages_id.200.json"), id=message_id)
        if created[message_id] is None:
            body.pop("createdDateTime")
        else:
            body["createdDateTime"] = created[message_id]
        return 200, body

    mock.respond("get_transaction_message", handler=answer)
    return mock


def test_messages_reads_each_one_in_link_order_and_sorts_by_created_date_time() -> None:
    created = {M1: "2026-11-29T05:00:00.000Z", M2: "2026-11-28T03:26:10.145Z", M3: "2026-11-28T03:26:10.145Z"}
    t = transaction([{"href": "/transaction-messages/" + m} for m in (M1, M3, M2)])
    with messages_mock(created) as mock:
        messages = mock.client.transactions.messages(t)
        # One read per link, one at a time, in link order.
        assert [c.path.rsplit("/", 1)[1] for c in mock.calls if c.operation == "get_transaction_message"] == [
            M1, M3, M2]
    assert all(isinstance(m, astrada.TransactionMessage) for m in messages)
    # Oldest first; M3 and M2 have the same time and keep their link order.
    assert [str(m.id) for m in messages] == [M3, M2, M1]


def test_messages_puts_a_message_whose_time_cannot_be_read_last() -> None:
    created = {M1: None, M2: "2026-11-29T05:00:00.000Z", M3: "2026-11-28T03:26:10.145Z"}
    t = transaction([{"href": "/transaction-messages/" + m} for m in (M1, M2, M3)])
    with messages_mock(created) as mock:
        messages = mock.client.transactions.messages(t)
    assert [str(m.id) for m in messages] == [M3, M2, M1]
    assert messages[-1].created_date_time is None


def test_messages_of_a_transaction_without_messages_sends_nothing() -> None:
    with messages_mock({}) as mock:
        assert mock.client.transactions.messages(transaction([])) == []
        assert [c.operation for c in mock.calls if c.operation == "get_transaction_message"] == []


def test_messages_raises_a_read_error_as_it_is() -> None:
    created = {M1: "2026-11-29T05:00:00.000Z", M2: "2026-11-28T03:26:10.145Z", M3: None}
    t = transaction([{"href": "/transaction-messages/" + m} for m in (M1, M2, M3)])
    with messages_mock(created, fail=M2) as mock:
        with pytest.raises(astrada.NotFoundError):
            mock.client.transactions.messages(t)
        # It stops at the failed read.
        assert [c.path.rsplit("/", 1)[1] for c in mock.calls if c.operation == "get_transaction_message"] == [
            M1, M2]


def test_messages_without_a_messages_api_raises_before_any_read() -> None:
    from astrada.exceptions import ApiValueError
    from astrada.resources import Transactions
    t = transaction([{"href": "/transaction-messages/" + M1}])
    with pytest.raises(ApiValueError, match="no transaction messages API"):
        Transactions(object()).messages(t)


def test_messages_sends_the_correlation_id_on_each_read() -> None:
    created = {M1: "2026-11-29T05:00:00.000Z", M2: "2026-11-28T03:26:10.145Z"}
    t = transaction([{"href": "/transaction-messages/" + m} for m in (M1, M2)])
    with messages_mock(created) as mock:
        mock.client.transactions.messages(t, correlation_id="corr-1")
        reads = [c for c in mock.calls if c.operation == "get_transaction_message"]
    assert len(reads) == 2
    assert all({k.lower(): v for k, v in c.headers.items()}.get("x-correlation-id") == "corr-1" for c in reads)


# ---------------------------------------------------------------------------------------------
# expanded


def test_expanded_transaction_gives_each_key_typed_and_none_when_absent() -> None:
    body = recorded("GET_transactions_id.200.json")
    t = astrada.Transaction.from_dict(body)
    assert t is not None
    every = astrada.expanded(t)
    assert isinstance(every, astrada.ExpandedTransaction)
    assert isinstance(every.card, astrada.Card) and str(every.card.id) == body["_embedded"]["card"]["id"]
    assert isinstance(every.card_subscription, astrada.CardSubscription)
    assert isinstance(every.cardholder, astrada.Cardholder)

    only_card = dict(body, _embedded={"card": body["_embedded"]["card"]})
    t = astrada.Transaction.from_dict(only_card)
    assert t is not None
    some = astrada.expanded(t)
    assert some.card is not None and some.card_subscription is None and some.cardholder is None

    del body["_embedded"]
    t = astrada.Transaction.from_dict(body)
    assert t is not None
    assert astrada.expanded(t) == astrada.ExpandedTransaction()


def test_expanded_card_subscription_and_card() -> None:
    sub_body = recorded("GET_card-subscriptions.200.json")["_embedded"]["cardSubscriptions"][0]
    card_body = recorded("GET_cards_id.200.json")
    cardholder_body = recorded("GET_transactions_id.200.json")["_embedded"]["cardholder"]

    sub = astrada.CardSubscription.from_dict(dict(sub_body, _embedded={"card": card_body}))
    assert sub is not None
    from_sub = astrada.expanded(sub)
    assert isinstance(from_sub, astrada.ExpandedCardSubscription)
    assert isinstance(from_sub.card, astrada.Card) and from_sub.cardholder is None
    bare_sub = astrada.CardSubscription.from_dict({k: v for k, v in sub_body.items() if k != "_embedded"})
    assert bare_sub is not None
    assert astrada.expanded(bare_sub) == astrada.ExpandedCardSubscription()

    card = astrada.Card.from_dict(dict(card_body, _embedded={"cardholder": cardholder_body}))
    assert card is not None
    from_card = astrada.expanded(card)
    assert isinstance(from_card, astrada.ExpandedCard)
    assert isinstance(from_card.cardholder, astrada.Cardholder)
    bare_card = astrada.Card.from_dict({k: v for k, v in card_body.items() if k != "_embedded"})
    assert bare_card is not None
    assert astrada.expanded(bare_card).cardholder is None


def test_expanded_with_the_mock_and_expand() -> None:
    body = recorded("GET_transactions_id.200.json")
    body["_embedded"] = {"cardholder": body["_embedded"]["cardholder"]}
    with MockAstrada() as mock:
        mock.respond("get_transaction", body)
        t = mock.client.transactions.get(body["id"], expand=["cardholder"])
        assert mock.calls[-1].query.get("expand") == ["cardholder"]
    every = astrada.expanded(t)
    assert every.cardholder is not None and every.card is None and every.card_subscription is None


def test_expanded_refuses_another_type() -> None:
    with pytest.raises(TypeError, match="Transaction, CardSubscription or Card"):
        astrada.expanded({"_embedded": {}})  # type: ignore[call-overload]


# ---------------------------------------------------------------------------------------------
# A transaction webhook's messages (event.messages)


def deliver(body: Dict[str, Any], event_type: str) -> "astrada.WebhookEvent[Any]":
    text = json.dumps(body)
    headers = astrada.sign_test_webhook(SECRET, text, event_type=event_type, timestamp=1764000000)
    return astrada.verify_webhook(text, headers, SECRET, now=1764000000)


def webhook_body(messages: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
    body = transaction_body([{"href": "/transaction-messages/%s" % M1}])
    body["supersededMessageIds"] = []
    if messages is not None:
        body["_embedded"] = {"messages": messages}
    return body


def test_a_transaction_webhook_with_messages() -> None:
    sent = [{"_links": {"self": {"href": "/transaction-messages/%s" % M1}}, "id": M1, "messageType": "AUTH_REQU",
             "network": "VISA", "result": "APPROVED", "dateTime": "2026-11-28T03:26:10Z"}]
    for event_type in ("transaction.created", "transaction.updated"):
        event = deliver(webhook_body(sent), event_type)
        assert [str(m.id) for m in event.messages] == [M1]
        assert isinstance(event.messages[0], astrada.TransactionWebhookMessage)
        assert event.messages[0].message_type == "AUTH_REQU"
        assert event.unreadable_messages == []


def test_a_transaction_webhook_without_messages_and_other_types_give_an_empty_list() -> None:
    assert deliver(webhook_body(None), "transaction.created").messages == []
    assert deliver(webhook_body([]), "transaction.updated").messages == []
    sub = recorded("GET_card-subscriptions.200.json")["_embedded"]["cardSubscriptions"][0]
    assert deliver(sub, "cardsubscription.created").messages == []


def test_a_transaction_webhook_body_that_does_not_fit_gives_messages_without_raising() -> None:
    # Not a transaction at all (no self link under /transactions/): the SDK's own refusal, as before.
    with pytest.raises(astrada.WebhookEventTypeMismatchError):
        deliver({"id": "x"}, "transaction.created")
    # A transaction body that does not fit the model: unreadable, and messages still read.
    body = webhook_body([{"id": M1, "messageType": "AUTH_REQU"}])
    body["id"] = "not-a-uuid"
    event = deliver(body, "transaction.created")
    assert event.unreadable
    assert [str(m.id) for m in event.messages] == [M1]
