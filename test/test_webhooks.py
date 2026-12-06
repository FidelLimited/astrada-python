# coding: utf-8
"""Tests for astrada.webhooks.verify_webhook against two known deliveries:

- SVIX: the test vector published with the Svix and Standard Webhooks libraries;
- ASTRADA: a delivery signed by the svix library 1.36.0 (the version service-webhooks-platform
  uses) with a secret made the way Astrada makes them, base64 of a UUID with no whsec_ prefix.
"""

import json
import unittest
from pathlib import Path

import pytest

import astrada
from astrada import WebhookVerificationError, verify_webhook

SVIX = dict(
    secret="whsec_MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw",  # gitleaks:allow (test vector)
    id="msg_p5jXN8AQM9LWM0D4loKWxJek",
    timestamp=1614265330,
    body='{"test": 2432232314}',
    signature="v1,g0hM9SsE+OTPJTGt/tmIKtSyZlE3uFJELVlNIOLJ1OE=",
)
ASTRADA = dict(
    secret="OGYxNGU0NWYtY2VlYS00NjdhLTlkMmItMWEyYjNjNGQ1ZTZm",  # gitleaks:allow (test vector)
    id="msg_2Qh7Yx0Example",
    timestamp=1764000000,
    body='{"type":"transaction.created","data":{"id":"txn-1"}}',
    signature="v1,ugIbG2sIrsoxOkgpZ737QRM1NgtSDpGCDnpIVrDPAtE=",
)
EVENT = {"type": "transaction.created", "data": {"id": "txn-1"}}


def headers(v, prefix="webhook"):
    return {
        f"{prefix}-id": v["id"],
        f"{prefix}-timestamp": str(v["timestamp"]),
        f"{prefix}-signature": v["signature"],
    }


class TestVerifyWebhook(unittest.TestCase):
    def test_accepts_the_published_svix_vector(self):
        result = verify_webhook(SVIX["body"], headers(SVIX), SVIX["secret"], now=SVIX["timestamp"])
        self.assertEqual(result.raw, {"test": 2432232314})

    def test_accepts_an_astrada_secret_with_either_header_set(self):
        a = ASTRADA
        self.assertEqual(verify_webhook(a["body"], headers(a), a["secret"], now=a["timestamp"]).raw, EVENT)
        self.assertEqual(
            verify_webhook(a["body"].encode(), headers(a, "svix"), a["secret"], now=a["timestamp"]).raw,
            EVENT,
        )
        upper = {k.upper(): v for k, v in headers(a).items()}
        self.assertEqual(verify_webhook(a["body"], upper, a["secret"], now=a["timestamp"]).raw, EVENT)

    def test_accepts_any_matching_entry_in_a_multi_signature_header(self):
        a = ASTRADA
        h = headers(a)
        h["webhook-signature"] = "v1,bm90IHRoZSBzaWduYXR1cmU= " + a["signature"]
        self.assertEqual(verify_webhook(a["body"], h, a["secret"], now=a["timestamp"]).raw, EVENT)

    def test_rejects_a_changed_body_a_wrong_secret_and_a_missing_header(self):
        a = ASTRADA
        with self.assertRaises(WebhookVerificationError):
            verify_webhook(a["body"].replace("txn-1", "txn-2"), headers(a), a["secret"], now=a["timestamp"])
        with self.assertRaises(WebhookVerificationError):
            verify_webhook(a["body"], headers(a), SVIX["secret"], now=a["timestamp"])
        h = headers(a)
        del h["webhook-signature"]
        with self.assertRaises(WebhookVerificationError):
            verify_webhook(a["body"], h, a["secret"], now=a["timestamp"])

    def test_rejects_a_delivery_more_than_five_minutes_off(self):
        a = ASTRADA
        verify_webhook(a["body"], headers(a), a["secret"], now=a["timestamp"] + 300)
        for offset in (301, -301):
            with self.assertRaises(WebhookVerificationError):
                verify_webhook(a["body"], headers(a), a["secret"], now=a["timestamp"] + offset)


class TestTransactionWebhookMessages(unittest.TestCase):
    """A transaction webhook keeps _embedded.messages, with each dateTime a datetime."""

    def test_embedded_messages_survive(self):
        import base64
        import datetime
        import hashlib
        import hmac
        import json

        from astrada import TransactionWebhookMessage
        from astrada.models.transaction import Transaction

        # The shape of the docs' "Transaction with Projected TransactionMessage Data" sample.
        body = json.dumps({
            "_links": {"self": {"href": "/transactions/0b4f3c5e-8a1d-4f2b-9c3e-6d7a8b9c0d1e"}, "subaccount": {"href": "/subaccounts/5a6b7c8d-9e0f-4a1b-8c2d-3e4f5a6b7c8d"},
                       "card": {"href": "/cards/1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f"}, "messages": [{"href": "/transaction-messages/2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f6a"}]},
            "acceptor": {"city": "LONDON", "country": "GBR", "mcc": "5734", "state": "LND"},
            "cardId": "1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f", "cardholderBillingCurrency": "GBP", "cardholderBillingHoldAmount": 0,
            "cardholderBillingSettledAmount": 0.81, "createdAt": "2024-05-01T06:41:43.810Z",
            "descriptor": "Uber", "id": "0b4f3c5e-8a1d-4f2b-9c3e-6d7a8b9c0d1e", "network": "MASTERCARD", "status": "SETTLED",
            "subaccountId": "5a6b7c8d-9e0f-4a1b-8c2d-3e4f5a6b7c8d", "transactionCurrency": "USD", "transactionHoldAmount": 0,
            "transactionOccurrenceDate": "2024-05-01", "transactionSettledAmount": 1,
            "updatedAt": "2024-05-02T08:41:43.810Z",
            "_embedded": {"messages": [
                {"_links": {"self": {"href": "/transaction-messages/2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f6a"}}, "approvalCode": "537254",
                 "transactionReference": "IWVQ22_2024-04-24", "dateTime": "2024-04-24T13:39:45",
                 "id": "2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f6a", "messageType": "FINL_ADVC", "network": "MASTERCARD", "result": "APPROVED"},
                {"id": "3e4f5a6b-7c8d-4e9f-8a1b-2c3d4e5f6a7b", "messageType": "AUTH_REQU", "network": "VISA", "dateTime": "2024-04-24T13:39:45Z"},
            ]},
        })
        secret, ts, msg_id = ASTRADA["secret"], 1764000000, "msg_messages"
        mac = hmac.new(base64.b64decode(secret), f"{msg_id}.{ts}.{body}".encode(), hashlib.sha256)
        for event_type in ("transaction.created", "transaction.updated"):
            event = verify_webhook(body, {
                "webhook-id": msg_id, "webhook-timestamp": str(ts),
                "webhook-signature": "v1," + base64.b64encode(mac.digest()).decode(),
                "webhook-event-type": event_type,
            }, secret, now=ts)
            self.assertIsInstance(event.data, Transaction)
            messages = event.messages
            self.assertEqual(len(event.data.embedded.additional_properties["messages"]), 2)
            self.assertIn('"dateTime"', event.data.to_json())  # data still writes the JSON names
            self.assertEqual(len(messages), 2)
            self.assertEqual(messages[0].approval_code, "537254")
            self.assertIsNone(messages[0].date_time.tzinfo)  # Mastercard local time
            self.assertEqual(messages[1].date_time,
                             datetime.datetime(2024, 4, 24, 13, 39, 45, tzinfo=datetime.timezone.utc))
            self.assertIsInstance(messages[0], TransactionWebhookMessage)
            self.assertEqual(str(event.data.id), "0b4f3c5e-8a1d-4f2b-9c3e-6d7a8b9c0d1e")

    def test_one_unreadable_message_keeps_the_others(self):
        import base64
        import hashlib
        import hmac
        import json

        body = json.dumps({
            "_links": {"self": {"href": "/transactions/0b4f3c5e-8a1d-4f2b-9c3e-6d7a8b9c0d1e"}},
            "id": "0b4f3c5e-8a1d-4f2b-9c3e-6d7a8b9c0d1e",
            "_embedded": {"messages": [
                {"id": "2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f6a", "dateTime": "2024-04-24T13:39:45Z"},
                {"id": "not-a-uuid", "dateTime": "2024-04-24T13:39:45Z"},
                {"id": "3e4f5a6b-7c8d-4e9f-8a1b-2c3d4e5f6a7b", "dateTime": "yesterday"},
                {"id": "4f5a6b7c-8d9e-4f0a-9b1c-2d3e4f5a6b7c", "dateTime": "2024-04-24T13:39:45"},
            ]},
        })
        secret, ts, msg_id = ASTRADA["secret"], 1764000000, "msg_mixed"
        mac = hmac.new(base64.b64decode(secret), f"{msg_id}.{ts}.{body}".encode(), hashlib.sha256)
        event = verify_webhook(body, {
            "webhook-id": msg_id, "webhook-timestamp": str(ts),
            "webhook-signature": "v1," + base64.b64encode(mac.digest()).decode(),
            "webhook-event-type": "transaction.created",
        }, secret, now=ts)
        self.assertEqual([str(m.id) for m in event.messages],
                         ["2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f6a", "4f5a6b7c-8d9e-4f0a-9b1c-2d3e4f5a6b7c"])
        self.assertEqual([m["id"] for m in event.unreadable_messages],
                         ["not-a-uuid", "3e4f5a6b-7c8d-4e9f-8a1b-2c3d4e5f6a7b"])


    def test_a_signed_body_that_does_not_fit_its_model_is_marked_unreadable(self):
        import base64
        import hashlib
        import hmac
        import json

        secret, ts, msg_id = ASTRADA["secret"], 1764000000, "msg_unreadable"
        for event_type, body, unreadable in (
            # A transaction's self link (so the body is of the kind the type names), unreadable.
            ("transaction.created", json.dumps({"_links": {"self": {"href": "/transactions/1"}},
                                                "id": "not-a-uuid"}), True),
            ("something.new", json.dumps({"id": "x"}), False),
            ("transaction.updated", json.dumps([1, 2]), True),
        ):
            mac = hmac.new(base64.b64decode(secret), f"{msg_id}.{ts}.{body}".encode(), hashlib.sha256)
            event = verify_webhook(body, {
                "webhook-id": msg_id, "webhook-timestamp": str(ts),
                "webhook-signature": "v1," + base64.b64encode(mac.digest()).decode(),
                "webhook-event-type": event_type,
            }, secret, now=ts)
            self.assertIs(event.unreadable, unreadable)
            self.assertEqual(event.data, json.loads(body))


    def test_a_stored_delivery_is_read_again_without_a_signature(self):
        import datetime
        import json

        from astrada import parse_stored_webhook
        from astrada.models.transaction import Transaction

        body = json.dumps({"id": "not-a-uuid"})
        event = parse_stored_webhook(body, "transaction.created", "msg_stored", 1764000000)
        self.assertTrue(event.unreadable)
        self.assertEqual((event.id, event.timestamp, event.raw), ("msg_stored", 1764000000, {"id": "not-a-uuid"}))
        self.assertFalse(parse_stored_webhook(body.encode(), "something.new", "msg_2", 1).unreadable)
        # A modelled event, replayed from each stored form of body and timestamp.
        transaction = {
            "_links": {"self": {"href": "/t"}, "subaccount": {"href": "/s"}, "card": {"href": "/c"},
                       "messages": [{"href": "/m"}]},
            "acceptor": {"city": "LONDON", "country": "GBR", "mcc": "5734", "state": "LND"},
            "cardId": "1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f", "cardholderBillingCurrency": "GBP",
            "cardholderBillingHoldAmount": 0, "cardholderBillingSettledAmount": 0.81,
            "createdAt": "2024-05-01T06:41:43.810Z", "descriptor": "Uber",
            "id": "0b4f3c5e-8a1d-4f2b-9c3e-6d7a8b9c0d1e", "network": "MASTERCARD", "status": "SETTLED",
            "subaccountId": "5a6b7c8d-9e0f-4a1b-8c2d-3e4f5a6b7c8d", "transactionCurrency": "USD",
            "transactionHoldAmount": 0, "transactionOccurrenceDate": "2024-05-01", "transactionSettledAmount": 1,
            "updatedAt": "2024-05-02T08:41:43.810Z",
        }
        text = json.dumps(transaction)
        when = datetime.datetime(2025, 11, 24, 16, 0, tzinfo=datetime.timezone.utc)
        for stored_body in (text, text.encode(), memoryview(text.encode()), bytearray(text.encode()), transaction):
            for stored_time in (1764000000, "1764000000", when, "2025-11-24T16:00:00Z",
                                "2025-11-24T17:00:00+01:00", "2025-11-24T16:00:00.1Z", "2025-11-24T16:00:00+0000",
                                "2025-11-24T16:00Z", "2025-11-24T17:00+01:00"):
                event = parse_stored_webhook(stored_body, "transaction.updated", "msg_t", stored_time)
                self.assertIsInstance(event.data, Transaction)
                self.assertFalse(event.unreadable)
                self.assertEqual(event.timestamp, 1764000000)
        for bad in (dict(event_type=""), dict(event_type="  "), dict(id=""), dict(timestamp="yesterday"),
                    dict(timestamp=float("nan")), dict(timestamp=float("inf")), dict(timestamp=1764000000000),
                    dict(timestamp=10**400), dict(timestamp="9" * 400),
                    dict(timestamp="1764000000000"), dict(timestamp=-1), dict(timestamp=None),
                    dict(timestamp="2025-11-24T16:00:00"), dict(timestamp="2025-11-24 16:00:00"),
                    dict(timestamp=datetime.datetime(2025, 11, 24, 16, 0)), dict(body=42), dict(body="not json")):
            args = dict(body=text, event_type="transaction.updated", id="msg_t", timestamp=1)
            args.update(bad)
            with self.assertRaises(ValueError, msg=repr(bad)):
                parse_stored_webhook(**args)
        # A delivery without a type header replays as plain JSON, as verify_webhook gives it.
        untyped = parse_stored_webhook(text, None, "msg_n", 1764000000)
        self.assertIsNone(untyped.type)
        self.assertEqual(untyped.data["descriptor"], "Uber")


if __name__ == "__main__":
    unittest.main()


def test_parse_stored_webhook_takes_strict_like_verify_webhook():
    """A stored body without a required field: read as None by default, unreadable with strict."""
    body = json.dumps({"_links": {"self": {"href": "/transactions/1"}}})
    lenient = astrada.parse_stored_webhook(body, "transaction.created", "msg_1", 1700000000)
    assert not lenient.unreadable and lenient.data.id is None
    strict = astrada.parse_stored_webhook(body, "transaction.created", "msg_1", 1700000000, strict=True)
    assert strict.unreadable and strict.unreadable_field


# One body per event type, with the fields of the samples in the Event Types reference.
SAMPLE_BODIES = {
    "transactionmessage.created": {"_links": {"self": {"href": "/transaction-messages/9c1f"}},
                                   "id": "9c1f", "messageType": "AUTH_REQU"},
    "transaction.created": {"_links": {"self": {"href": "/transactions/8848"}}, "id": "8848"},
    "cardsubscription.created": {"_links": {"self": {"href": "/card-subscriptions/1b67"}}, "id": "1b67"},
    "cardholder.updated": {"_links": {"self": {"href": "/cards/4d1f/cardholder"}}, "firstName": "A"},
    "banklink.completed": {"bankLinkId": "enrollment_amex_7f2c", "bankAccounts": []},
    "bankaccount.state_changed": {"bankAccountId": "3a8f", "state": "auth_required",
                                  "previousState": "active", "reason": "consent_expiring"},
    "banktransaction.created": {"id": "7f2a", "bankAccountId": "3a8f", "bankAccountName": "Checking",
                                "date": "2025-10-15", "amount": 42.5, "currency": "USD"},
    "banktransaction.deleted": {"id": "7f2a", "bankAccountId": "3a8f",
                                "deletedAt": "2026-07-11T04:52:10.000Z", "reason": "provider_removed"},
    "transaction.match.created": {"matchId": "b1c2", "confidence": "HIGH", "score": 0.88,
                                  "cardTransaction": {"id": "9c8b"}, "reasons": [],
                                  "matches": [{"id": "7f2a", "bankAccountId": "3a8f"}]},
    "transaction.match.deleted": {"matchId": "b1c2", "bankTransactionId": "7f2a",
                                  "cardTransactionId": "9c8b", "reason": "rematch_superseded"},
    "networkbulkfeed.statechanged": {"_links": {"self": {"href": "/network-bulk-feeds/8848"}},
                                     "id": "8848", "newState": "active", "oldState": "submitted"},
    "enrichment.merchant.created": {"_links": {"message": {"href": "/transaction-messages/8848"}},
                                    "id": "6fb8", "merchant": {"name": "Amazon"}},
}
# The pairs whose bodies are the same resource: only the header tells them apart.
SAME_BODY = {("transaction.created", "transaction.updated"),
             ("cardsubscription.created", "cardsubscription.updated")}


def test_each_event_body_fits_only_its_own_type():
    """No body passes under another known type's header, siblings included (a
    banktransaction.deleted body under banktransaction.created, a transaction.match.deleted body
    under transaction.match.created, and the reverse), except the .created/.updated pairs of one
    resource, which have the same body."""
    from astrada.webhooks import EVENT_SHAPES, event_type_fits

    for body_type, body in SAMPLE_BODIES.items():
        for header in EVENT_SHAPES:
            same = header == body_type or (body_type, header) in SAME_BODY
            assert event_type_fits(header, body) is same, (body_type, header)


def test_a_deleted_body_under_a_created_header_is_refused():
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    for deleted, created in (("banktransaction.deleted", "banktransaction.created"),
                             ("transaction.match.deleted", "transaction.match.created")):
        body = json.dumps(SAMPLE_BODIES[deleted])
        headers = astrada.sign_test_webhook(secret, body, event_type=created)
        try:
            astrada.verify_webhook(body, headers, secret)
        except astrada.WebhookEventTypeMismatchError:
            continue
        raise AssertionError("%s body passed as %s" % (deleted, created))


def test_a_deleted_body_that_also_carries_the_created_fields_is_refused():
    """The two exceptions to "a field the API adds never fails the check" (as in the TypeScript SDK):
    a deletedAt that is not null, and a top-level reason, mark a deleted body."""
    from astrada.webhooks import event_type_fits

    deleted_transaction = dict(SAMPLE_BODIES["banktransaction.deleted"], amount=42.5,
                               date="2025-10-15", currency="USD")
    assert not event_type_fits("banktransaction.created", deleted_transaction)
    assert event_type_fits("banktransaction.deleted", deleted_transaction)
    assert event_type_fits("banktransaction.created",
                           dict(SAMPLE_BODIES["banktransaction.created"], deletedAt=None))
    deleted_match = dict(SAMPLE_BODIES["transaction.match.deleted"], matches=[{"id": "7f2a"}],
                         confidence="HIGH")
    assert not event_type_fits("transaction.match.created", deleted_match)
    assert event_type_fits("transaction.match.deleted", deleted_match)


def test_signing_and_verifying_use_the_raw_body_bytes():
    """The HMAC is over "<id>.<timestamp>." plus the body's bytes, never a decoded string: a body
    that is not UTF-8 signs and verifies, and then fails only as not JSON (a payload error)."""
    import base64
    import hashlib
    import hmac

    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    body = b"\xff"
    headers = astrada.sign_test_webhook(secret, body, msg_id="msg_raw", timestamp=1700000000)
    key = base64.b64decode(secret[len("whsec_"):])
    expected = hmac.new(key, b"msg_raw.1700000000." + body, hashlib.sha256).digest()
    assert headers["webhook-signature"] == "v1," + base64.b64encode(expected).decode()
    try:
        astrada.verify_webhook(body, headers, secret, now=1700000000)
    except astrada.WebhookPayloadError as error:
        assert error.not_json and "not JSON" in str(error), error  # the signature matched
    else:
        raise AssertionError("a body that is not JSON was accepted")


def test_a_null_reason_on_a_created_match_counts_as_absent():
    """service-banking never sends a top-level reason on a created match and never a null one on a
    deleted match, so only a non-null reason marks a deleted body (the Java and TypeScript SDKs'
    rule). A deleted match still needs the reason key; a body with matchId, confidence and
    "reason": null fits neither rule."""
    from astrada.webhooks import event_type_fits

    created = SAMPLE_BODIES["transaction.match.created"]
    assert "reason" not in created
    assert event_type_fits("transaction.match.created", dict(created, reason=None))
    assert not event_type_fits("transaction.match.created", dict(created, reason="rematch_superseded"))
    neither = {"matchId": "b1c2d3e4-f5a6-7b8c-9d0e-1f2a3b4c5d6e", "confidence": "high", "reason": None}
    assert not event_type_fits("transaction.match.created", neither)
    assert not event_type_fits("transaction.match.deleted", neither)


def test_a_deleted_match_needs_match_id_bank_transaction_id_and_reason():
    """As in the Event Types reference sample, and the same rule as the TypeScript and Java SDKs."""
    from astrada.webhooks import event_type_fits

    sample = {"matchId": "b1c2d3e4-f5a6-7b8c-9d0e-1f2a3b4c5d6e",
              "bankTransactionId": "7f2a9c4e-3b1d-4e8f-a5c7-6d0e2f9b8a3c",
              "cardTransactionId": "9c8b7a6d-5e4f-3c2b-1a0d-9e8f7c6b5a4d",
              "reason": "rematch_superseded"}
    assert event_type_fits("transaction.match.deleted", sample)
    for missing in ("matchId", "bankTransactionId", "reason"):
        body = {k: v for k, v in sample.items() if k != missing}
        assert not event_type_fits("transaction.match.deleted", body), missing


def test_a_signed_body_that_is_not_json_raises_webhook_not_json_error():
    """It came from Astrada and a retry cannot fix it (keep it, answer 2xx), so it is a payload
    error; it is also a verification error, as 3.0.0 to 3.0.2 raised, so their endpoints keep
    working. 400 stays for a bad signature, a stale timestamp or missing headers."""
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    body = "not json {"
    headers = astrada.sign_test_webhook(secret, body, msg_id="msg_j", event_type="transaction.created")
    for check in (lambda: astrada.verify_webhook(body, headers, secret),
                  lambda: astrada.WebhookHandler(secret).handle(body, headers)):
        # The README's order: the not-JSON error first, so the delivery is kept.
        try:
            check()
        except astrada.WebhookNotJsonError as error:
            assert isinstance(error, astrada.WebhookPayloadError) and error.not_json
            assert error.event.id == "msg_j" and error.event.raw == body.encode()
            assert error.event.unreadable and error.event.type == "transaction.created"
        else:
            raise AssertionError("a body that is not JSON was accepted")
        # A 3.0.2 endpoint's order: the verification error catches it too (it answered 400).
        try:
            check()
        except astrada.WebhookVerificationError as error:
            assert isinstance(error, astrada.WebhookNotJsonError)
        else:
            raise AssertionError("a body that is not JSON was accepted")
    forged = dict(headers, **{"webhook-signature": "v1,AAAA"})
    stale = astrada.sign_test_webhook(secret, body, msg_id="msg_s", timestamp=1)
    for bad in (forged, stale, {"webhook-id": "msg_x"}):
        try:
            astrada.verify_webhook(body, bad, secret)
        except astrada.WebhookPayloadError:
            raise AssertionError("an unverified delivery became a payload error")
        except astrada.WebhookVerificationError:
            continue
        raise AssertionError("an unverified delivery passed")


def test_handle_raises_the_not_json_error_itself_and_calls_no_handler():
    """With a typed and a "*" handler registered, handle() raises the WebhookNotJsonError that
    verify_webhook raised, not a payload or verification error made from it, so not_json and the
    subclass survive. Its event holds the body's bytes in raw and data (there is no parsed JSON),
    as the WebhookEvent and WebhookNotJsonError docstrings say."""
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    body = b"not json {"
    headers = astrada.sign_test_webhook(secret, body, msg_id="msg_h", event_type="transaction.created")
    webhooks = astrada.WebhookHandler(secret)
    called = []
    webhooks.on("transaction.created")(called.append)
    webhooks.on("*")(called.append)
    try:
        webhooks.handle(body, headers)
    except astrada.WebhookPayloadError as error:
        assert type(error) is astrada.WebhookNotJsonError and error.not_json
        assert error.event.raw == body and error.event.data == body
        assert isinstance(error.event.raw, bytes)
        assert error.event.unreadable and error.event.unreadable_problem == "the body is not JSON"
    else:
        raise AssertionError("a body that is not JSON was accepted")
    assert called == []
    # The bytes store and read back as the docstring says: parse_stored_webhook takes them (and
    # says the stored body is not JSON, as it is).
    try:
        astrada.parse_stored_webhook(body, "transaction.created", "msg_h", 1700000000)
    except ValueError as stored:
        assert "not JSON" in str(stored)
    else:
        raise AssertionError("a stored body that is not JSON was read")


def test_the_not_json_message_without_a_type_header():
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    headers = astrada.sign_test_webhook(secret, "nope", msg_id="msg_u")
    try:
        astrada.verify_webhook("nope", headers, secret)
    except astrada.WebhookNotJsonError as error:
        assert str(error) == "The delivery msg_u is signed, but its body is not JSON"
    else:
        raise AssertionError("a body that is not JSON was accepted")



RECORDED_WEBHOOKS = sorted((Path(__file__).resolve().parent / "recorded" / "webhooks")
                           .glob("transactionmessage-created-*.json"))


def test_real_transaction_message_deliveries_fit_their_type_and_no_other():
    """Five sandbox transactionmessage.created bodies (2026-12-01, anonymised): no _links at all."""
    from astrada.webhooks import EVENT_SHAPES, event_type_fits

    assert len(RECORDED_WEBHOOKS) == 5
    for path in RECORDED_WEBHOOKS:
        body = json.loads(path.read_text())
        assert "_links" not in body
        assert [t for t in EVENT_SHAPES if event_type_fits(t, body)] == ["transactionmessage.created"], path


def test_real_transaction_message_deliveries_reach_a_typed_handler():
    """Through the real check and handle path, lenient and strict, each reaches the
    transactionmessage.created handler as a TransactionMessage."""
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    for strict in (False, True):
        handler = astrada.WebhookHandler(secret, strict=strict)
        received = []
        handler.on("transactionmessage.created")(received.append)
        for path in RECORDED_WEBHOOKS:
            raw = path.read_text()
            headers = astrada.sign_test_webhook(secret, raw, event_type="transactionmessage.created")
            event = handler.handle(raw, headers)
            assert not event.unreadable, (path, strict, event.unreadable_field, event.unreadable_problem)
            assert isinstance(event.data, astrada.TransactionMessage)
            assert str(event.data.id) == json.loads(raw)["id"] and event.data.links is None
            # The payload model has no _links field: the delivery reads as sent, strict or not.
            payload = event.payload_as(astrada.TransactionMessageWebhookPayload)
            assert payload is not None and str(payload.id) == json.loads(raw)["id"], (path, strict)
        assert len(received) == 5
    # Strict still names any other missing required field.
    body = json.loads(RECORDED_WEBHOOKS[0].read_text())
    del body["messageType"]
    body["_links"] = {"self": {"href": "/transaction-messages/%s" % body["id"]}}
    raw = json.dumps(body)
    headers = astrada.sign_test_webhook(secret, raw, event_type="transactionmessage.created")
    event = astrada.verify_webhook(raw, headers, secret, strict=True)
    assert event.unreadable and event.unreadable_field == "messageType"
    for missing in ("dateTime", "network"):
        body = json.loads(RECORDED_WEBHOOKS[0].read_text())
        del body[missing]
        raw = json.dumps(body)
        headers = astrada.sign_test_webhook(secret, raw, event_type="transactionmessage.created")
        event = astrada.verify_webhook(raw, headers, secret, strict=True)
        assert event.unreadable and event.unreadable_field == missing
    body = json.loads(RECORDED_WEBHOOKS[0].read_text())
    del body["dateTime"]
    raw = json.dumps(body)
    headers = astrada.sign_test_webhook(secret, raw, event_type="transactionmessage.created")
    event = astrada.verify_webhook(raw, headers, secret, strict=True)
    assert event.unreadable and event.unreadable_field == "dateTime"


def test_a_transaction_message_body_with_a_self_link_elsewhere_is_refused():
    from astrada.webhooks import event_type_fits

    body = json.loads(RECORDED_WEBHOOKS[0].read_text())
    assert not event_type_fits("transactionmessage.created",
                               dict(body, _links={"self": {"href": "/transactions/1"}}))
    assert event_type_fits("transactionmessage.created",
                           dict(body, _links={"self": {"href": "/transaction-messages/1"}}))
    for missing in ("id", "messageType", "cardId"):
        assert not event_type_fits("transactionmessage.created",
                                   {k: v for k, v in body.items() if k != missing}), missing
    # id and messageType need values; a null cardId still fits (the key is what counts).
    for empty in ("id", "messageType"):
        assert not event_type_fits("transactionmessage.created", dict(body, **{empty: None})), empty
    assert event_type_fits("transactionmessage.created", dict(body, cardId=None))


def test_a_stored_real_transaction_message_reads_strictly():
    """parse_stored_webhook (the replay reader) reads the real bodies strictly too, and still names
    a missing network."""
    for path in RECORDED_WEBHOOKS:
        event = astrada.parse_stored_webhook(path.read_text(), "transactionmessage.created",
                                             "msg_1", 1764586074, strict=True)
        assert not event.unreadable and isinstance(event.data, astrada.TransactionMessage)
        assert isinstance(event.payload, astrada.TransactionMessageWebhookPayload)
    body = json.loads(RECORDED_WEBHOOKS[0].read_text())
    del body["network"]
    event = astrada.parse_stored_webhook(body, "transactionmessage.created", "msg_1", 1764586074,
                                         strict=True)
    assert event.unreadable and event.unreadable_field == "network"



def test_bank_transaction_rules_follow_what_the_producer_always_sends():
    """service-banking can leave bankAccountId out of both bank transaction events (it is
    `bankAccount?.id || metadata?.bankAccountId`); neither rule asks for it. The same rules as the
    TypeScript and Java SDKs."""
    from astrada.webhooks import event_type_fits

    created = {k: v for k, v in SAMPLE_BODIES["banktransaction.created"].items() if k != "bankAccountId"}
    deleted = {k: v for k, v in SAMPLE_BODIES["banktransaction.deleted"].items() if k != "bankAccountId"}
    assert event_type_fits("banktransaction.created", created)
    assert event_type_fits("banktransaction.deleted", deleted)
    assert event_type_fits("banktransaction.created", {"id": "7f2a", "amount": 1})
    assert event_type_fits("banktransaction.deleted", {"id": "7f2a", "deletedAt": "2026-07-11T04:52:10Z"})
    for missing in ("id", "amount"):
        assert not event_type_fits("banktransaction.created",
                                   {k: v for k, v in created.items() if k != missing}), missing
    for missing in ("id", "deletedAt"):
        assert not event_type_fits("banktransaction.deleted",
                                   {k: v for k, v in deleted.items() if k != missing}), missing
    # A null value counts as present (only transactionmessage.created's id and messageType need
    # values): a created bank transaction with "amount": null still fits.
    assert event_type_fits("banktransaction.created", dict(created, amount=None))
    # A match.created body fits on matchId and matches; confidence is not asked for.
    match = {k: v for k, v in SAMPLE_BODIES["transaction.match.created"].items() if k != "confidence"}
    assert event_type_fits("transaction.match.created", match)
    assert not event_type_fits("transaction.match.created",
                               {k: v for k, v in match.items() if k != "matches"})


def test_an_empty_date_time_reads_as_none_and_strict_names_a_required_one():
    """The Mastercard clearing mapper can send "" for dateTime and transmissionDateTime when it has
    no date. Lenient (the default) reads it as None and never raises, in the message and in a
    transaction's messages; strict reports a required date-time sent as "", naming the field."""
    secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="
    body = dict(json.loads(RECORDED_WEBHOOKS[1].read_text()), dateTime="", transmissionDateTime="")
    raw = json.dumps(body)
    headers = astrada.sign_test_webhook(secret, raw, event_type="transactionmessage.created")
    event = astrada.verify_webhook(raw, headers, secret)
    assert not event.unreadable, (event.unreadable_field, event.unreadable_problem)
    assert event.data.date_time is None and event.data.transmission_date_time is None
    strict = astrada.verify_webhook(raw, headers, secret, strict=True)
    assert strict.unreadable and strict.unreadable_field in ("dateTime", "transmissionDateTime")
    for field in ("dateTime", "transmissionDateTime"):
        one = json.dumps(dict(json.loads(RECORDED_WEBHOOKS[1].read_text()), **{field: ""}))
        one_headers = astrada.sign_test_webhook(secret, one, event_type="transactionmessage.created")
        assert not astrada.verify_webhook(one, one_headers, secret).unreadable
        refused = astrada.verify_webhook(one, one_headers, secret, strict=True)
        assert refused.unreadable and refused.unreadable_field == field, field
    recorded = json.loads((Path(__file__).resolve().parent / "recorded" /
                           "GET_transactions_id.200.json").read_text())["body"]
    transaction = dict(recorded, _embedded={"messages": [{"id": "00000000-0000-4000-8000-000000000001",
                                                          "messageType": "FINL_ADVC", "dateTime": ""}]})
    raw = json.dumps(transaction)
    headers = astrada.sign_test_webhook(secret, raw, event_type="transaction.created")
    event = astrada.verify_webhook(raw, headers, secret)
    assert [m.date_time for m in event.messages] == [None] and not event.unreadable_messages


def test_the_banking_error_text_is_a_title_not_a_code():
    """A Banking API answer {statusCode, message, error}: "error" names the HTTP status, a title.
    An OAuth error body {error, error_description} keeps "error" as its code, as in 3.0.2."""
    error = astrada.ApiException(status=400, reason="Bad Request", body=json.dumps(
        {"statusCode": 400, "message": "bankLinkId must be a string", "error": "Bad Request"}))
    assert error.code is None
    assert (error.title, error.detail) == ("Bad Request", "bankLinkId must be a string")
    oauth = astrada.ApiException(status=401, reason="Unauthorized", body=json.dumps(
        {"error": "invalid_client", "error_description": "Invalid client or Invalid client credentials"}))
    assert (oauth.code, oauth.detail) == ("invalid_client", "Invalid client or Invalid client credentials")
    coded = astrada.ApiException(status=403, reason="Forbidden", body=json.dumps(
        {"title": "Forbidden", "detail": "No", "errorCode": "CARD_ENROLLMENT_OFF", "error": "x"}))
    assert (coded.code, coded.title) == ("CARD_ENROLLMENT_OFF", "Forbidden")


def test_a_stored_timestamp_string_is_read_in_the_forms_it_always_was():
    """The ISO 8601 forms parse_stored_webhook takes, read without a regular expression, on every
    supported Python (3.10's fromisoformat takes neither Z nor +HHMM): the same strings as before
    are taken, and the same are refused."""
    from astrada.webhooks import _stored_seconds

    for text in ("2025-11-24T16:00:00Z", "2025-11-24t16:00:00z", "2025-11-24T17:00:00+01:00",
                 "2025-11-24T17:00:00+0100", "2025-11-24T10:30:00-05:30", "2025-11-24T16:00Z",
                 "2025-11-24T17:00+01:00", "2025-11-24T16:00:00.1Z", "2025-11-24T16:00:00.123Z",
                 "2025-11-24T16:00:00.123456789Z", "2025-11-24T16:00.9Z", "2025-11-24T16:00:00Z\n"):
        assert _stored_seconds(text) == 1764000000, text
    assert _stored_seconds("1970-01-01T00:00:01.999999+00:00") == 1
    for text in ("2025-11-24T16:00:00", "2025-11-24 16:00:00Z", "2025-11-24T16:00:00+01",
                 "2025-11-24T16:00:00+1:00", "2025-11-24T16:00:00+01:00:00", "2025-11-24T16:00:00.Z",
                 "2025-11-24T16:00:Z", "2025-11-24T16Z", " 2025-11-24T16:00:00Z", "2025-11-24T16:00:00Z ",
                 "2025-11-24T16:00:00Z\n\n", "2025-11-24T16:00:00UTC", "2025-11-24T16:00:00−" "01:00",
                 "25-11-24T16:00:00Z", "2025-1-24T16:00:00Z", "2025-02-30T16:00:00Z",
                 "2025-11-24T16:00:00+24:00", "٢٠٢٥-11-24T16:00:00Z", ""):
        with pytest.raises(ValueError):
            _stored_seconds(text)


def test_the_self_link_rules_compare_path_segments():
    """The event shapes read the self link with the URL parser and compare its path segment by
    segment: a link to one item of the collection fits, a link to the collection, to a longer name
    or to a relative path does not."""
    from astrada.webhooks import event_type_fits

    def body(href):
        return {"_links": {"self": {"href": href}}}

    for href, fits in (("/cards/c1/cardholder", True), ("https://api.astrada.co/cards/c1/cardholder?x=1", True),
                       ("/cards//cardholder", False), ("/cards/c1/cardholder/", False),
                       ("/cards/a/b/cardholder", False), ("cards/c1/cardholder", False),
                       ("/cards/c1/cardholders", False), ("/cards/c1", False)):
        assert event_type_fits("cardholder.updated", body(href)) is fits, href
    for href, fits in (("/transactions/t1", True), ("https://h/transactions/t1#x", True), ("/transactions/", True),
                       ("/transactions/t1/messages", True), ("/transactions", False), ("/transactionsx/t1", False),
                       ("transactions/t1", False), ("//transactions/t1", False), ("/card-subscriptions/s1", False)):
        assert event_type_fits("transaction.created", body(href)) is fits, href
    assert event_type_fits("cardsubscription.updated", body("/card-subscriptions/s1"))
    assert not event_type_fits("cardsubscription.updated", body("/card-subscription/s1"))
    assert event_type_fits("networkbulkfeed.statechanged", dict(body("/network-bulk-feeds/f1"), newState="X"))
    assert not event_type_fits("networkbulkfeed.statechanged", dict(body("/network-bulk-feed/f1"), newState="X"))
    assert event_type_fits("transactionmessage.created", body("/transaction-messages/m1"))
    assert not event_type_fits("transactionmessage.created", body("/transaction-messages"))
