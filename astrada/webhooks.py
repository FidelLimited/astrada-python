# coding: utf-8
"""Checks that a webhook came from Astrada. Hand-written; not generated.

Astrada delivers webhooks through Svix. Each delivery carries ``webhook-id``, ``webhook-timestamp``
and ``webhook-signature`` headers (Svix also sends the same values as ``svix-id``, ``svix-timestamp``
and ``svix-signature``). The signature is ``v1,`` + base64(HMAC-SHA256(key, "{id}.{timestamp}.{body}")),
where the key is the base64-decoded webhook secret returned once by ``POST /webhooks``.
"""

import base64
import binascii
import hashlib
import hmac
import json
import math
import time
from datetime import datetime
from typing import (
    Any, Callable, Dict, Generic, List, Literal, Mapping, Optional, Tuple, Type, TypeVar, Union,
    overload,
)
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

from astrada import _response_check
from astrada import models as _models
from astrada._lenient import lenient
from astrada._path_template import PathTemplate
from astrada.enums import EventType
from astrada.exceptions import AstradaError
from astrada.models.bank_account_state_changed_webhook_payload import (
    BankAccountStateChangedWebhookPayload,
)
from astrada.models.bank_link_completed_webhook_payload import BankLinkCompletedWebhookPayload
from astrada.models.bank_transaction_created_webhook_payload import (
    BankTransactionCreatedWebhookPayload,
)
from astrada.models.bank_transaction_deleted_webhook_payload import (
    BankTransactionDeletedWebhookPayload,
)
from astrada.models.card_subscription import CardSubscription
from astrada.models.card_subscription_webhook_payload import CardSubscriptionWebhookPayload
from astrada.models.cardholder import Cardholder
from astrada.models.cardholder_webhook_payload import CardholderWebhookPayload
from astrada.models.merchant_enrichment_webhook_payload import MerchantEnrichmentWebhookPayload
from astrada.models.network_bulk_feed_webhook_payload import NetworkBulkFeedWebhookPayload
from astrada.models.transaction import Transaction
from astrada.models.transaction_match_created_webhook_payload import (
    TransactionMatchCreatedWebhookPayload,
)
from astrada.models.transaction_match_deleted_webhook_payload import (
    TransactionMatchDeletedWebhookPayload,
)
from astrada.models.transaction_message import TransactionMessage
from astrada.models.transaction_message_webhook_payload import TransactionMessageWebhookPayload
from astrada.models.transaction_webhook_payload import TransactionWebhookPayload


class WebhookVerificationError(AstradaError):
    """The delivery must be rejected: a bad signature, a stale timestamp or missing webhook headers
    (answer 400), or its subclass :class:`WebhookEventTypeMismatchError`, a body that is not the
    kind of object its event type names (keep a copy, then answer 2xx)."""


class WebhookEventTypeMismatchError(WebhookVerificationError):
    """The ``webhook-event-type`` header names a type whose body shape this body does not have.

    The signature covers the delivery's id, timestamp and body, not that header. A body with a
    top-level ``eventType`` names its type under the signature: the delivery is dispatched on it,
    and a header that disagrees is refused (``signed_event_type`` is the body's). A body without
    it is checked against the shape of the type the header names (:func:`event_type_fits`), and a
    signed body sent again under another type is refused; then a ``.created`` and an ``.updated``
    of one resource look the same, so the header chooses.

    Catch it before ``WebhookVerificationError``, keep the raw body, the headers and the message,
    then answer 2xx: Astrada's retry would send the same delivery, so a retry cannot fix it, and
    after a 2xx the event is not sent again (the kept copy is all there is of it).
    """

    def __init__(self, event_type: str, signed_event_type: Optional[str] = None) -> None:
        self.event_type = event_type
        self.signed_event_type = signed_event_type
        if signed_event_type is not None:
            message = ("The webhook-event-type header says %s but the signed body's eventType is "
                       "%s" % (event_type, signed_event_type))
        else:
            message = ("The body does not have the shape of a %s event (webhook-event-type is not "
                       "signed)" % event_type)
        super().__init__(message)


EVENT_TYPES: Tuple[str, ...] = (
    "transactionmessage.created",
    "transaction.created",
    "transaction.updated",
    "banklink.completed",
    "bankaccount.state_changed",
    "banktransaction.created",
    "banktransaction.deleted",
    "transaction.match.created",
    "transaction.match.deleted",
    "cardsubscription.created",
    "cardsubscription.updated",
    "cardholder.updated",
    "networkbulkfeed.statechanged",
    "enrichment.merchant.created",
)
"""The event types of the Event Types reference, as plain strings. :class:`astrada.EventType` has
the same values as named members (``EventType.TRANSACTION_CREATED``); prefer it in new code. A type
not listed here still reaches ``WebhookHandler.on`` and ``verify_webhook``, with ``data`` as the
parsed JSON."""

T = TypeVar("T")
M = TypeVar("M", bound=BaseModel)


def _self_href(body: Dict[str, Any]) -> Optional[str]:
    """The path of the body's self link: a relative href, or the path part of an absolute one."""
    links = body.get("_links")
    link = links.get("self") if isinstance(links, dict) else None
    href = link if isinstance(link, str) else link.get("href") if isinstance(link, dict) else None
    if not isinstance(href, str):
        return None  # (a bare link string, as some answers send, is taken as the href above)
    return urlsplit(href).path


def _under(path: str, collection: str) -> bool:
    """Whether ``path`` is below ``/<collection>/``: compared segment by segment."""
    segments = path.split("/")
    return len(segments) > 2 and segments[0] == "" and segments[1] == collection


def _self_under(collection: str) -> Callable[[Dict[str, Any]], bool]:
    return lambda body: _under(_self_href(body) or "", collection)


_CARDHOLDER = PathTemplate("/cards/{cardId}/cardholder")


def _has(*keys: str) -> Callable[[Dict[str, Any]], bool]:
    return lambda body: all(key in body for key in keys)


def _transaction_message(body: Dict[str, Any]) -> bool:
    """A transactionmessage.created body: a self link under /transaction-messages/ when it has one,
    else an ``id`` and a ``messageType`` with values and a ``cardId`` key (null fits: a bank-built
    message can have no card). Real deliveries carry no ``_links`` (seen in the sandbox 2026-12-01).
    A self link elsewhere is refused. The same rule as the TypeScript and Java SDKs."""
    href = _self_href(body)
    if href is not None:
        return _under(href, "transaction-messages")
    return body.get("id") is not None and body.get("messageType") is not None and "cardId" in body


# Each rule asks only for what the producer always sets (origin/main of each service, read
# 2026-12-01), the same rules as the TypeScript and Java SDKs. A key whose value is null counts as
# present, except the id and messageType of a transactionmessage.created body. JSON drops a field
# the producer sets to undefined, so a field built as `a || b` with no null fallback is not required.
EVENT_SHAPES: Dict[str, Callable[[Dict[str, Any]], bool]] = {
    # service-transactions-platform src/domain/entities/transaction-message-webhook.ts:20,25,35
    # (id, messageType always; cardId always, maybe null); real deliveries have no _links.
    "transactionmessage.created": _transaction_message,
    # service-transactions-platform src/data-mappers/transaction.ts:94 (the self link).
    "transaction.created": _self_under("transactions"),
    "transaction.updated": _self_under("transactions"),
    # service-card-subscription src/core/models/cards-subscription-service/
    # cards-subscription-service-model.mts:106 (the self link).
    "cardsubscription.created": _self_under("card-subscriptions"),
    "cardsubscription.updated": _self_under("card-subscriptions"),
    # service-card-subscription src/core/models/cards-service/card-resource.mts:52
    # (buildCardholderWebhookHalson: the self link /cards/{id}/cardholder).
    "cardholder.updated": lambda b: _CARDHOLDER.match(_self_href(b) or ""),
    # service-banking apps/banking-api/src/common/services/webhook.service.ts:527-529.
    "banklink.completed": _has("bankLinkId", "bankAccounts"),
    # webhook.service.ts:601-604 (bankAccountId, state and previousState are typed strings).
    "bankaccount.state_changed": _has("bankAccountId", "state", "previousState"),
    # webhook.service.ts:189-217: id and amount always; bankAccountId (191-192) is
    # `bankAccount?.id || metadata?.bankAccountId` and dropped when neither has it, so it is not
    # asked for. A deleted body (278-284) has a deletedAt, which a created one never has.
    "banktransaction.created": lambda b: _has("id", "amount")(b) and b.get("deletedAt") is None,
    # webhook.service.ts:278-284: id and deletedAt (282) always; bankAccountId (280-281) can be left
    # out, so it is not asked for.
    "banktransaction.deleted": _has("id", "deletedAt"),
    # service-banking webhook.service.ts (origin/main 9246d134):424-452: matchId (427) and the
    # literal matches array (440) always, and `reasons` (439, plural), never a top-level reason
    # (confidence comes from the stored match and is not asked for). A deleted match (347-352)
    # always has a reason (351), from a required parameter typed 'bank_transaction_retired' |
    # 'rematch_superseded' (331), so it is never null. Only a non-null top-level reason refuses a
    # created body: "reason": null counts as absent. The same rule as the Java and TypeScript SDKs.
    "transaction.match.created": lambda b: _has("matchId", "matches")(b) and b.get("reason") is None,
    # webhook.service.ts:347-352: matchId, bankTransactionId and reason always (key presence).
    "transaction.match.deleted": _has("matchId", "bankTransactionId", "reason"),
    # service-network-bulk-feed src/services/network-bulk-feed-webhook-emission-service.ts:50
    # (newState) and the feed's self link.
    "networkbulkfeed.statechanged": lambda b: _self_under("network-bulk-feeds")(b) and "newState" in b,
    # service-enrichments src/core/models/merchant-enrichment.ts:25 (merchant).
    "enrichment.merchant.created": _has("merchant"),
}
"""The shape of each event type's body: the resource its self link names (the path part, so an
absolute href fits too), or the fields that tell the bank, match and enrichment events apart. A
transactionmessage.created body without a self link (as real deliveries are) fits by its ``id`` and
``messageType`` values and its ``cardId`` key. The rules only ask for fields that must be there, so
a field the API adds later never refuses a delivery, with two exceptions that tell a deleted body
from a created one: a ``banktransaction.created`` body with a non-null ``deletedAt``, and a
``transaction.match.created`` body with a non-null top-level ``reason``, are refused. An event type
newer than this SDK has no rule and passes. The same rules as the TypeScript and Java SDKs."""


def _signed_event_type(header: Optional[str], body: Any, shape_check: bool = True) -> Optional[str]:
    """The event type to dispatch on. A body with a top-level ``eventType`` names
    its own type under the signature: that is used, and a ``webhook-event-type`` header that says
    otherwise is refused. A body without it is checked against the shape of the type the header
    names (:func:`event_type_fits`)."""
    signed = body.get("eventType") if isinstance(body, dict) else None
    if isinstance(signed, str) and signed:
        if header is not None and header != signed:
            raise WebhookEventTypeMismatchError(header, signed)
        return signed
    if shape_check and not event_type_fits(header, body):
        raise WebhookEventTypeMismatchError(str(header))
    return header


def event_type_fits(event_type: Optional[str], body: Any) -> bool:
    """Whether ``body`` has the shape of ``event_type``'s body. An event type this SDK does not know,
    a missing type and a body that is not a JSON object fit (they are read as JSON)."""
    shape = EVENT_SHAPES.get(event_type or "")
    return shape is None or not isinstance(body, dict) or shape(body)


EVENT_MODELS: Dict[str, Any] = {
    "transactionmessage.created": TransactionMessage,
    "transaction.created": Transaction,
    "transaction.updated": Transaction,
    "cardsubscription.created": CardSubscription,
    "cardsubscription.updated": CardSubscription,
    "cardholder.updated": Cardholder,
}
"""The event types whose ``WebhookEvent.data`` is an API resource model. For the other event types
(bank linking, network bulk feeds, merchant enrichment) ``data`` stays the parsed JSON, as it
always was; ``WebhookEvent.payload`` gives every event type's body as a model
(:data:`EVENT_PAYLOAD_MODELS`)."""


EVENT_PAYLOAD_MODELS: Dict[str, Any] = {
    "transactionmessage.created": TransactionMessageWebhookPayload,
    "transaction.created": TransactionWebhookPayload,
    "transaction.updated": TransactionWebhookPayload,
    "cardsubscription.created": CardSubscriptionWebhookPayload,
    "cardsubscription.updated": CardSubscriptionWebhookPayload,
    "cardholder.updated": CardholderWebhookPayload,
    "banklink.completed": BankLinkCompletedWebhookPayload,
    "bankaccount.state_changed": BankAccountStateChangedWebhookPayload,
    "banktransaction.created": BankTransactionCreatedWebhookPayload,
    "banktransaction.deleted": BankTransactionDeletedWebhookPayload,
    "transaction.match.created": TransactionMatchCreatedWebhookPayload,
    "transaction.match.deleted": TransactionMatchDeletedWebhookPayload,
    "networkbulkfeed.statechanged": NetworkBulkFeedWebhookPayload,
    "enrichment.merchant.created": MerchantEnrichmentWebhookPayload,
}
"""Each event type's body model from the API definition (the ``*WebhookPayload`` models), which
``WebhookEvent.payload`` reads the body as. Every type in :data:`EVENT_TYPES` has one. The
``transactionmessage.created`` model does not ask for ``_links``, which real deliveries leave out
(seen in the sandbox 2026-12-01)."""


class TransactionWebhookMessage(BaseModel):
    """One of the transaction messages a transaction webhook carries in ``_embedded.messages``.

    This is a short form of a transaction message (``_links``, ``id``, ``messageType``,
    ``network``, ``result``, ``dateTime``, ``approvalCode``, ``transactionReference``), so every
    field may be missing. Any other key the webhook sends is kept as an extra attribute under its
    JSON name. ``date_time`` is naive for a Mastercard message (merchant's local time), in UTC for
    Visa and Amex, and in a zone the definition does not state for others such as ``OPEN_BANKING``; read the full message with ``get_transaction_message`` for the other fields.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    links: Optional[Dict[str, Any]] = Field(default=None, alias="_links")
    id: Optional[UUID] = None
    message_type: Optional[str] = Field(default=None, alias="messageType")
    network: Optional[str] = None
    result: Optional[str] = None
    date_time: Optional[datetime] = Field(default=None, alias="dateTime")
    approval_code: Optional[str] = Field(default=None, alias="approvalCode")
    transaction_reference: Optional[str] = Field(default=None, alias="transactionReference")

    @field_validator("date_time", mode="before")
    @classmethod
    def _empty_date_time(cls, value: Any) -> Any:
        """"" (the Mastercard clearing mapper can send it when it has no date) reads as None."""
        return None if value == "" else value


class WebhookEvent(Generic[T]):
    """A verified webhook delivery. ``WebhookEvent[Transaction]`` is one whose ``data`` is a
    ``Transaction`` (what :meth:`WebhookHandler.on` gives a ``"transaction.created"`` handler).

    :ivar id: the delivery's ``webhook-id`` (the same on every retry of one event; use it to
        ignore repeats)
    :ivar type: the event type from the ``webhook-event-type`` header, for example
        ``"transaction.created"``; None if the header is missing. The signature does not cover
        this header (Svix signs the id, the timestamp and the body), so :func:`verify_webhook`
        refuses a body that is not the kind of object it names (``WebhookEventTypeMismatchError``);
        it cannot tell a ``.created`` from an ``.updated`` of one resource
    :ivar timestamp: when the delivery was signed, Unix seconds
    :ivar data: the body as a model (``Transaction``, ``TransactionMessage``, ``CardSubscription``
        or ``Cardholder``) for those event types, else the parsed JSON. On the event of a
        :class:`WebhookNotJsonError` there is no parsed JSON: ``data`` is the body's bytes. For a
        model of every event type's body, read :attr:`payload`
    :ivar raw: the parsed JSON body, on every event you receive. On the event of a
        :class:`WebhookNotJsonError` it is the body's bytes, as received; store it as it is
        (:func:`parse_stored_webhook` takes bytes or the parsed JSON alike)
    :ivar messages: for ``transaction.created`` and ``transaction.updated``, the body's
        ``_embedded.messages`` as ``TransactionWebhookMessage`` objects (``data`` keeps them as
        sent, in ``data.embedded.additional_properties["messages"]``); an empty list otherwise.
        A message this SDK cannot read is left out of it and listed in ``unreadable_messages``
    :ivar unreadable_messages: those messages as sent (dicts); usually empty
    :ivar unreadable: True when the event type has a model but this body does not fit it (often an
        SDK older than the event); ``data`` is then the parsed JSON. The signature was correct, so
        store the delivery first, then answer 5xx so Astrada delivers it again; answer 2xx only once
        it is stored. After updating the SDK, read the stored copy with
        :func:`parse_stored_webhook`. Answer 400 only for a ``WebhookVerificationError`` other
        than ``WebhookEventTypeMismatchError`` (keep a copy of that one, then answer 2xx).
    :ivar unreadable_field: when ``unreadable``, the path of the field that did not fit
        (``transactionOccurrenceDate``, ``_embedded.messages[0].id``); empty when the whole body
        did not fit
    :ivar unreadable_problem: when ``unreadable``, what was wrong with that field
    """

    def __init__(
        self, id: str, type: Optional[str], timestamp: int, data: T, raw: Any, strict: bool = False
    ) -> None:
        self.id = id
        self.type = type
        self.timestamp = timestamp
        self.data: T = data
        self.raw = raw
        self._strict = strict
        self._payload: Any = None
        self._payload_read = False
        self.messages, self.unreadable_messages = _split_messages(type, data)
        model = EVENT_MODELS.get(type or "")
        self.unreadable: bool = model is not None and not isinstance(data, model)
        self.unreadable_field: str = ""
        self.unreadable_problem: str = ""
        if self.unreadable and model is not None:
            self.unreadable_field, self.unreadable_problem = _locate(
                model, _strict_view(type, raw) if strict else raw, strict)

    @property
    def payload(self) -> Any:
        """The body as its event type's model from :data:`EVENT_PAYLOAD_MODELS`, for every event
        type: ``BankLinkCompletedWebhookPayload`` for ``banklink.completed``,
        ``NetworkBulkFeedWebhookPayload`` for ``networkbulkfeed.statechanged`` and so on. None when
        the type has no model (a type newer than this SDK, or no type header), when the body is not
        a JSON object, or when it does not fit the model. Read the same way as ``data`` (lenient
        unless the read is strict), and only when first asked for. ``data``, ``raw`` and
        ``unreadable`` do not depend on it. For a typed value, use :meth:`payload_as`."""
        if not self._payload_read:
            self._payload = _event_payload(self.type, self.raw, self._strict)
            self._payload_read = True
        return self._payload

    def payload_as(self, model: Type[M]) -> Optional[M]:
        """:attr:`payload` when it is a ``model`` (for example
        ``event.payload_as(astrada.BankLinkCompletedWebhookPayload)``), else None."""
        payload = self.payload
        return payload if isinstance(payload, model) else None

    def __repr__(self) -> str:
        return "WebhookEvent(id=%r, type=%r, data=%s)" % (
            self.id, self.type, type(self.data).__name__
        )


def _locate(model: Any, raw: Any, strict: bool = False) -> Tuple[str, str]:
    """The path and problem of the first field of ``raw`` that ``model`` cannot read."""
    if not isinstance(raw, dict):
        return "", "the body is %s, not a JSON object" % type(raw).__name__
    try:
        with lenient(strict):
            model.from_dict(raw)
    except Exception as error:  # noqa: BLE001 - locating what failed
        with lenient(strict):
            return _response_check.locate(raw, model.__name__, _models, error)
    return "", ""


def _strict_view(event_type: Optional[str], raw: Any) -> Any:
    """The body a strict read checks. A transactionmessage.created delivery carries no ``_links``
    (seen in the sandbox 2026-12-01), though the TransactionMessage resource requires it, so a strict
    read checks every other field on a copy with a placeholder self link; the event's data keeps
    ``links`` None, as the delivery sent nothing."""
    if event_type == "transactionmessage.created" and isinstance(raw, dict) and "_links" not in raw:
        return dict(raw, _links={"self": {"href": "/transaction-messages/%s" % raw.get("id")}})
    return raw


def _event_data(event_type: Optional[str], raw: Any, strict: bool = False) -> Any:
    model = EVENT_MODELS.get(event_type or "")
    if model is None or not isinstance(raw, dict):
        return raw
    try:
        view = _strict_view(event_type, raw) if strict else raw
        with lenient(strict):
            data = model.from_dict(view)
        if view is not raw:
            # Every other field passed the strict read; the data is the body as sent.
            with lenient(False):
                data = model.from_dict(raw)
        return data
    except Exception:
        # A body this SDK cannot read as the model still reaches the handler, as a dict.
        return raw


def _event_payload(event_type: Optional[str], raw: Any, strict: bool = False) -> Any:
    """``raw`` as ``event_type``'s payload model; None when there is none or it does not fit."""
    model = EVENT_PAYLOAD_MODELS.get(event_type or "")
    if model is None or not isinstance(raw, dict):
        return None
    try:
        with lenient(strict):
            return model.from_dict(raw)
    except Exception:  # noqa: BLE001 - a body that does not fit has no payload; data still has it
        return None


def _split_messages(event_type: Optional[str], data: Any) -> Tuple[List[TransactionWebhookMessage], List[Any]]:
    """A transaction webhook's ``_embedded.messages``: those this SDK reads, typed, and the others
    as sent. One unreadable message does not hide the rest."""
    if event_type not in ("transaction.created", "transaction.updated"):
        return [], []
    embedded = data.get("_embedded") if isinstance(data, dict) else getattr(data, "embedded", None)
    extra = embedded if isinstance(embedded, dict) else getattr(embedded, "additional_properties", None)
    raw = extra.get("messages") if isinstance(extra, dict) else None
    if not isinstance(raw, list):
        return [], []
    good: List[TransactionWebhookMessage] = []
    bad: List[Any] = []
    for m in raw:
        try:
            good.append(TransactionWebhookMessage.model_validate(m))
        except Exception:
            bad.append(m)
    return good, bad


def _header(headers: Mapping[str, Any], name: str) -> Optional[str]:
    for key, value in headers.items():
        if key.lower() == name:
            if isinstance(value, (list, tuple)):
                return value[0] if value else None
            return value
    return None


def _secret_key(secret: str) -> bytes:
    encoded = secret[len("whsec_"):] if secret.startswith("whsec_") else secret
    try:
        key = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError):
        raise WebhookVerificationError("The webhook secret is not base64")
    if not key:
        raise WebhookVerificationError("The webhook secret is empty")
    return key


def verify_webhook(
    payload: Union[bytes, str],
    headers: Mapping[str, Any],
    secret: str,
    tolerance_seconds: int = 300,
    now: Optional[float] = None,
    *,
    strict: bool = False,
) -> "WebhookEvent[Any]":
    """Check the signature and age of a webhook delivery and return it as a :class:`WebhookEvent`.

    :param payload: the raw request body, exactly as received (do not parse and re-serialise it)
    :param headers: the request headers (any mapping; names are matched case-insensitively)
    :param secret: the webhook's ``secret``, as returned when the webhook was created
    :param tolerance_seconds: largest accepted difference between the delivery time and now
    :param now: the current Unix time; for tests
    :param strict: a body that leaves out a field the definition requires is unreadable
        (``event.unreadable_field`` names it); by default the field is read as None
    :raises WebhookNotJsonError: signed, but the body is not JSON (a ``WebhookPayloadError`` and a
        ``WebhookVerificationError``; catch it first): keep it and answer 2xx, as a retry would send
        the same bytes
    :raises WebhookVerificationError: when the delivery must be rejected (answer 400), including
        ``WebhookEventTypeMismatchError`` when the body is not the kind its event type names (keep
        a copy of that one, then answer 2xx: a retry would send the same delivery)
    """
    msg_id = _header(headers, "webhook-id") or _header(headers, "svix-id")
    timestamp = _header(headers, "webhook-timestamp") or _header(headers, "svix-timestamp")
    signatures = _header(headers, "webhook-signature") or _header(headers, "svix-signature")
    if not msg_id or not timestamp or not signatures:
        raise WebhookVerificationError(
            "Missing webhook-id, webhook-timestamp or webhook-signature header"
        )

    try:
        sent_at = int(timestamp)
    except ValueError:
        raise WebhookVerificationError("Invalid webhook-timestamp header")
    current = int(time.time() if now is None else now)
    # A range check, the same as the other SDKs (no subtraction that could overflow there).
    if not current - tolerance_seconds <= sent_at <= current + tolerance_seconds:
        raise WebhookVerificationError("The webhook timestamp is outside the accepted window")

    body = payload if isinstance(payload, bytes) else payload.encode("utf-8")
    signed = msg_id.encode("utf-8") + b"." + timestamp.encode("utf-8") + b"." + body
    expected = hmac.new(_secret_key(secret), signed, hashlib.sha256).digest()

    # The header can hold several space-separated "v1,<signature>" entries (during secret rotation).
    for entry in signatures.split(" "):
        version, _, signature = entry.partition(",")
        if version != "v1" or not signature:
            continue
        try:
            received = base64.b64decode(signature)
        except (binascii.Error, ValueError):
            continue
        if hmac.compare_digest(received, expected):
            try:
                raw = json.loads(body)
            except ValueError:
                # Signed by Astrada, so not a forgery, and a retry would send the same bytes: keep it
                # and answer 2xx. WebhookNotJsonError is a payload error and, as in 3.0.0 to 3.0.2,
                # a verification error, so an endpoint that answers 400 to those keeps working.
                unreadable: WebhookEvent[Any] = WebhookEvent(
                    msg_id, _header(headers, "webhook-event-type"), sent_at, body, body, strict)
                unreadable.unreadable = True
                unreadable.unreadable_problem = "the body is not JSON"
                raise WebhookNotJsonError(unreadable) from None
            event_type = _signed_event_type(_header(headers, "webhook-event-type"), raw)
            return WebhookEvent(msg_id, event_type, sent_at, _event_data(event_type, raw, strict),
                                raw, strict)

    raise WebhookVerificationError("No matching webhook signature")


_MAX_UNIX_SECONDS = 10**11
"""Unix seconds up to this (year 5138) are read as seconds; a larger number is likely milliseconds."""


def _digits(text: str, count: int) -> bool:
    """Whether ``text`` is ``count`` decimal digits."""
    return len(text) == count and all(c.isdecimal() for c in text)


def _iso_with_offset(text: str) -> Optional[str]:
    """``text`` (``YYYY-MM-DDTHH:MM[:SS][.fraction]`` then ``Z`` or ``+HH:MM``, ``+HHMM``; the
    ``T`` and ``Z`` in either case) in the form Python 3.10's ``datetime.fromisoformat`` reads
    (seconds, six fraction digits, ``+HH:MM``), or None when it is not that form. Read character
    by character; the date and time values themselves are checked by ``fromisoformat``. A single
    trailing newline is accepted, as it always was."""
    if text.endswith("\n"):
        text = text[:-1]
    if not (len(text) >= 16 and _digits(text[0:4], 4) and text[4] == "-" and _digits(text[5:7], 2)
            and text[7] == "-" and _digits(text[8:10], 2) and text[10] in "Tt"
            and _digits(text[11:13], 2) and text[13] == ":" and _digits(text[14:16], 2)):
        return None
    clock, rest = text[:16], text[16:]
    # A time without seconds (16:00Z) gets ":00", so the fraction follows the seconds.
    if rest.startswith(":"):
        if not _digits(rest[1:3], 2):
            return None
        clock, rest = clock + rest[:3], rest[3:]
    else:
        clock += ":00"
    fraction = "0"
    if rest.startswith("."):
        end = 1
        while end < len(rest) and rest[end].isdecimal():
            end += 1
        if end == 1:
            return None
        fraction, rest = rest[1:end], rest[end:]
    if rest in ("Z", "z"):
        offset = "+00:00"
    elif (len(rest) == 6 and rest[0] in "+-" and _digits(rest[1:3], 2) and rest[3] == ":"
          and _digits(rest[4:], 2)):
        offset = rest
    elif len(rest) == 5 and rest[0] in "+-" and _digits(rest[1:], 4):
        offset = rest[:3] + ":" + rest[3:]
    else:
        return None
    # Python 3.10's fromisoformat takes only 3 or 6 fraction digits: normalise to 6.
    return clock + "." + fraction.ljust(6, "0")[:6] + offset


def _stored_seconds(timestamp: Any) -> int:
    """The shared rule for a stored webhook timestamp: Unix seconds as a number or an all-digit
    string (the ``webhook-timestamp`` header's own form), an aware ``datetime``, or an ISO 8601
    string with ``Z`` or an offset. A naive ``datetime`` or an offset-less string would be read in
    the host's time zone, and milliseconds would land thousands of years ahead, so they are
    refused."""
    refuse = ValueError(
        "parse_stored_webhook needs a valid timestamp: Unix seconds (a number or an all-digit "
        "string), an aware datetime, or an ISO 8601 string with Z or an offset; got %r" % (timestamp,))
    if isinstance(timestamp, datetime):
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise refuse
        return int(timestamp.timestamp())
    if isinstance(timestamp, str) and timestamp.isdigit():
        timestamp = int(timestamp)
    if isinstance(timestamp, (int, float)) and not isinstance(timestamp, bool):
        # The range first: math.isfinite raises OverflowError on an int too large for a float.
        if isinstance(timestamp, float) and not math.isfinite(timestamp):
            raise refuse
        if not 0 <= timestamp <= _MAX_UNIX_SECONDS:
            raise refuse
        return int(timestamp)
    if isinstance(timestamp, str):
        readable = _iso_with_offset(timestamp)
        if readable is None:
            raise refuse
        try:
            return int(datetime.fromisoformat(readable).timestamp())
        except ValueError:
            raise refuse from None
    raise refuse


def parse_stored_webhook(
    body: Union[str, bytes, bytearray, memoryview, Dict[str, Any], List[Any]],
    event_type: Optional[str],
    id: str,
    timestamp: Union[int, float, str, datetime],
    *,
    strict: bool = False,
) -> "WebhookEvent[Any]":
    """A delivery your server verified earlier and stored, read again: for replaying an event this
    SDK could not read when it arrived (``event.unreadable``, or the missing messages of a partial
    delivery), after you update the SDK.

    It checks no signature (and the age limit of :func:`verify_webhook` would refuse a stored
    delivery anyway), so pass only what you stored after a successful check, never a body from a
    request, and keep that record of the check with the body. Skip ids you already handled, except
    a partial delivery; for a transaction apply it only if its ``updated_at`` is newer than your
    copy's, and for other resources fetch the current state first.

    :param body: the raw body as received (``str``, ``bytes``, ``bytearray`` or ``memoryview``), or
        the parsed JSON (a ``dict`` or ``list``, as read from a JSON column)
    :param event_type: the delivery's ``webhook-event-type`` (``event.type``); None when the
        delivery had no such header, as :func:`verify_webhook` allows (``data`` is then the JSON)
    :param id: the delivery's ``webhook-id`` (``event.id``)
    :param timestamp: the delivery's ``webhook-timestamp``: Unix seconds (a number or an all-digit
        string), an aware ``datetime``, or an ISO 8601 string with ``Z`` or an offset
    :param strict: as in :func:`verify_webhook` and :class:`WebhookHandler`: a body that leaves out
        a field the definition requires is unreadable (``event.unreadable_field`` names it); by
        default the field is read as None
    :raises WebhookEventTypeMismatchError: ``event_type`` and the body's ``eventType`` differ
    :raises ValueError: a blank ``event_type`` or an empty ``id``, an invalid timestamp (a naive
        ``datetime``, an offset-less string, milliseconds, infinity), a body of another type, or a
        body that is not JSON
    """
    if event_type is not None and (not isinstance(event_type, str) or not event_type.strip()):
        raise ValueError("parse_stored_webhook needs the stored webhook-event-type, or None when the "
                         "delivery had none (event_type is blank)")
    if not isinstance(id, str) or not id.strip():
        raise ValueError("parse_stored_webhook needs the stored webhook-id (id is empty)")
    seconds = _stored_seconds(timestamp)
    if isinstance(body, (dict, list)):
        raw: Any = body
    elif isinstance(body, (str, bytes, bytearray, memoryview)):
        try:
            raw = json.loads(bytes(body) if isinstance(body, memoryview) else body)
        except ValueError:
            raise ValueError("The stored %s delivery %s is not JSON" % (event_type, id)) from None
    else:
        raise ValueError("parse_stored_webhook needs the body as str, bytes, memoryview, dict or list")
    # Checked for its shape when it arrived (verify_webhook); here only a body's own eventType.
    event_type = _signed_event_type(event_type, raw, shape_check=False)
    return WebhookEvent(id, event_type, seconds, _event_data(event_type, raw, strict), raw, strict)


class WebhookPayloadError(AstradaError):
    """A signed delivery this SDK cannot read. ``event`` is the delivery, ``field`` the path of the
    field that did not fit (for example ``transactionOccurrenceDate``; empty when the whole body did
    not fit) and ``problem`` what was wrong.

    - ``not_json`` True: the body is not JSON (:func:`verify_webhook` raises it as its subclass
      :class:`WebhookNotJsonError`; ``event.raw`` and ``event.data`` are then the body's bytes,
      not parsed JSON). A retry would send the same bytes, so keep the delivery and answer 2xx.
    - ``not_json`` False: the body does not fit the model of its event type
      (:meth:`WebhookHandler.handle` raises it before a typed handler would get it; ``event.raw``
      is the parsed body). Store the delivery, answer 5xx so Astrada delivers it again, and read the
      stored copy with :func:`parse_stored_webhook` after updating the SDK.
    """

    def __init__(self, event: "WebhookEvent[Any]", not_json: bool = False) -> None:
        self.event = event
        self.not_json = not_json
        self.field = event.unreadable_field
        self.problem = event.unreadable_problem
        where = " at %s" % self.field if self.field else ""
        if not_json:
            message = "The %sdelivery %s is signed, but its body is not JSON" % (
                event.type + " " if event.type else "", event.id)
        else:
            message = "The %s delivery %s does not fit this SDK's model%s: %s" % (
                event.type, event.id, where, self.problem or "unreadable")
        super().__init__(message)


class WebhookNotJsonError(WebhookPayloadError, WebhookVerificationError):
    """A delivery whose signature checks but whose body is not JSON (``not_json`` is True). It came
    from Astrada and a retry would send the same bytes, so keep it and answer 2xx: catch it before
    ``WebhookVerificationError``.

    ``event.raw`` and ``event.data`` are the body's bytes, exactly as received, because there is no
    parsed JSON to give: on every other event they hold the parsed body. ``event.unreadable`` is
    True and ``event.unreadable_problem`` says the body is not JSON.

    It is a :class:`WebhookPayloadError` and also a :class:`WebhookVerificationError`, the error
    3.0.0 to 3.0.2 raised for it, so an endpoint written for those that answers 400 to a
    ``WebhookVerificationError`` keeps working."""

    def __init__(self, event: "WebhookEvent[Any]") -> None:
        super().__init__(event, not_json=True)

Handler = Callable[[WebhookEvent[T]], object]


class WebhookHandler:
    """Verify deliveries and call the handler registered for each event type::

        webhooks = astrada.WebhookHandler(secret=os.environ["ASTRADA_WEBHOOK_SECRET"])

        @webhooks.on(astrada.EventType.TRANSACTION_CREATED)
        def on_transaction(event: astrada.WebhookEvent[astrada.Transaction]) -> None:
            print(event.data.transaction_amount)

        # in your web framework's route:
        event = webhooks.handle(request_body_bytes, request_headers)

    The handler's ``event.data`` is typed by the event type: ``Transaction`` for
    ``transaction.created`` and ``transaction.updated``, ``TransactionMessage`` for
    ``transactionmessage.created``, ``CardSubscription`` for ``cardsubscription.*``, ``Cardholder``
    for ``cardholder.updated``, and the parsed JSON (a dict) for the others. ``event.payload`` is
    the body as its event type's model for every event type (:data:`EVENT_PAYLOAD_MODELS`).
    ``"*"`` registers a handler for every event type.

    :param secret: the webhook's ``secret``, as returned when the webhook was created
    :param tolerance_seconds: largest accepted difference between the delivery time and now
    :param strict: a body that leaves out a field the definition requires raises
        :class:`WebhookPayloadError` naming the field; by default the field is read as None
    """

    def __init__(self, secret: str, *, tolerance_seconds: int = 300, strict: bool = False) -> None:
        self.secret = secret
        self.tolerance_seconds = tolerance_seconds
        self.strict = strict
        self._handlers: Dict[str, List[Callable[[Any], object]]] = {}

    @overload
    def on(self, event_type: Literal["transaction.created", "transaction.updated"]
           ) -> Callable[[Handler[Transaction]], Handler[Transaction]]: ...

    @overload
    def on(self, event_type: Literal["transactionmessage.created"]
           ) -> Callable[[Handler[TransactionMessage]], Handler[TransactionMessage]]: ...

    @overload
    def on(self, event_type: Literal["cardsubscription.created", "cardsubscription.updated"]
           ) -> Callable[[Handler[CardSubscription]], Handler[CardSubscription]]: ...

    @overload
    def on(self, event_type: Literal["cardholder.updated"]
           ) -> Callable[[Handler[Cardholder]], Handler[Cardholder]]: ...

    # The same four for the EventType members, so the constant and the string type the handler
    # alike. Separate overloads: the string ones above keep their released signatures.
    @overload
    def on(self, event_type: Literal[EventType.TRANSACTION_CREATED, EventType.TRANSACTION_UPDATED]
           ) -> Callable[[Handler[Transaction]], Handler[Transaction]]: ...

    @overload
    def on(self, event_type: Literal[EventType.TRANSACTION_MESSAGE_CREATED]
           ) -> Callable[[Handler[TransactionMessage]], Handler[TransactionMessage]]: ...

    @overload
    def on(self, event_type: Literal[EventType.CARD_SUBSCRIPTION_CREATED,
                                     EventType.CARD_SUBSCRIPTION_UPDATED]
           ) -> Callable[[Handler[CardSubscription]], Handler[CardSubscription]]: ...

    @overload
    def on(self, event_type: Literal[EventType.CARDHOLDER_UPDATED]
           ) -> Callable[[Handler[Cardholder]], Handler[Cardholder]]: ...

    @overload
    def on(self, event_type: str) -> Callable[[Handler[Any]], Handler[Any]]: ...

    def on(self, event_type: str) -> Callable[[Handler[Any]], Handler[Any]]:
        """Register the decorated function for ``event_type``: an :class:`astrada.EventType` member
        or the same string (``"transaction.created"``), or ``"*"`` for every type."""
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("on() needs an event type, such as \"transaction.created\"")

        def register(handler: Handler[Any]) -> Handler[Any]:
            # Keyed by the plain string, so a member and its value register the same handler list.
            self._handlers.setdefault(str(event_type), []).append(handler)
            return handler

        return register

    def handle(
        self,
        payload: Union[bytes, str],
        headers: Mapping[str, Any],
        *,
        now: Optional[float] = None,
    ) -> "WebhookEvent[Any]":
        """Verify the delivery, then call each handler registered for its type, and each ``"*"``
        handler.

        A ``"*"`` handler gets every verified JSON delivery, an unreadable one included
        (``event.raw`` is the parsed body, ``event.unreadable`` is True), so it can store deliveries
        for a replay. A handler registered for the type gets only a delivery that fits the type's
        model; for one that does not, ``WebhookPayloadError`` is raised after the ``"*"`` handlers
        ran. A signed body that is not JSON reaches no handler: ``WebhookNotJsonError`` is raised
        first (its ``event.raw`` is the body's bytes).

        The event type comes from the ``webhook-event-type`` header, which the signature does not
        cover (Svix signs the id, the timestamp and the body, and Astrada's bodies do not name
        their event type). A body that is not the kind of object that type names is refused with
        ``WebhookEventTypeMismatchError`` (a ``WebhookVerificationError``); a ``.created`` and an
        ``.updated`` of one resource look the same, so the header chooses between those.

        Keep handlers short (record or queue the event, then return). Answer 2xx as soon as
        handling returns; do slow work afterwards.

        :param payload: the raw request body, exactly as received (do not parse and re-serialise it)
        :param headers: the request headers (any mapping; names are matched case-insensitively)
        :param now: the current Unix time; for tests
        :returns: the event (also when no handler is registered for its type)
        :raises WebhookVerificationError: reject the delivery (answer 400), except its subclass
            ``WebhookEventTypeMismatchError``: keep a copy, then answer 2xx
        :raises WebhookNotJsonError: signed, but the body is not JSON: keep it and answer 2xx
            (catch it before ``WebhookVerificationError``, which it also is)
        :raises WebhookPayloadError: signed, but the body does not fit its event type's model and a
            handler is registered for that type (store it and answer 5xx)
        """
        event = verify_webhook(payload, headers, self.secret, self.tolerance_seconds, now,
                               strict=self.strict)
        typed = self._handlers.get(event.type or "", []) if event.type != "*" else []
        catch_all = self._handlers.get("*", [])
        if event.unreadable:
            for handler in catch_all:
                handler(event)
            if typed:
                raise WebhookPayloadError(event)
            return event
        for handler in typed + catch_all:
            handler(event)
        return event


def sign_test_webhook(
    secret: str,
    body: Union[str, bytes, Mapping[str, Any]],
    *,
    event_type: Optional[str] = None,
    msg_id: Optional[str] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, str]:
    """The headers Astrada (Svix) would send with ``body``, signed with ``secret``: for testing your
    own webhook endpoint without a real delivery::

        body = json.dumps(sample)
        headers = astrada.sign_test_webhook(secret, body, event_type="transaction.created")
        response = test_client.post("/astrada/webhooks", data=body, headers=headers)

    Send ``body`` exactly as signed (a dict is serialised with ``json.dumps`` first; send that
    string). Never use it to sign anything that leaves your tests.

    :param secret: a webhook secret (``whsec_`` and base64); in tests, any such value your handler
        also uses
    :param body: the body to send, as ``str``, ``bytes`` or a dict
    :param event_type: sent as ``webhook-event-type`` when given
    :param msg_id: the ``webhook-id`` (default: a new ``msg_`` id)
    :param timestamp: the ``webhook-timestamp`` in Unix seconds (default: now)
    :returns: the headers: ``webhook-id``, ``webhook-timestamp``, ``webhook-signature``,
        ``Content-Type`` and, when given, ``webhook-event-type``
    """
    if isinstance(body, Mapping):
        raw = json.dumps(dict(body)).encode("utf-8")
    elif isinstance(body, str):
        raw = body.encode("utf-8")
    else:
        raw = bytes(body)
    msg_id = msg_id or "msg_" + uuid4().hex
    sent_at = str(int(time.time()) if timestamp is None else int(timestamp))
    signed = msg_id.encode("utf-8") + b"." + sent_at.encode("utf-8") + b"." + raw
    signature = base64.b64encode(hmac.new(_secret_key(secret), signed, hashlib.sha256).digest())
    headers = {
        "webhook-id": msg_id,
        "webhook-timestamp": sent_at,
        "webhook-signature": "v1," + signature.decode("ascii"),
        "Content-Type": "application/json",
    }
    if event_type:
        headers["webhook-event-type"] = event_type
    return headers
