# coding: utf-8
"""Related resources without reading ``_links`` or ``_embedded`` yourself. Hand-written; not
generated.

- :func:`message_ids`: the message ids a transaction's ``_links.messages`` lists, in link order.
  ``client.transactions.messages(transaction)`` reads those messages for you.
- :func:`expanded`: the resources ``expand=`` inlined on a transaction, a card subscription or a
  card, as an object with one optional field per resource.

The same helpers as the TypeScript, Java and PHP SDKs (``messageIds``, ``expanded``).
"""

from dataclasses import dataclass
from typing import Any, List, Mapping, Optional, Union, overload
from urllib.parse import unquote, urlsplit

from astrada.models.card import Card
from astrada.models.card_subscription import CardSubscription
from astrada.models.cardholder import Cardholder
from astrada.models.transaction import Transaction
from astrada.models.transaction_webhook_payload import TransactionWebhookPayload

TransactionLike = Union[Transaction, TransactionWebhookPayload, Mapping[str, Any]]
"""What :func:`message_ids` takes: a ``Transaction``, a transaction webhook's ``event.payload``
(``TransactionWebhookPayload``), or the transaction's JSON as a dict."""


def _href(link: Any) -> Optional[str]:
    """A link's href: a ``Link`` model, a dict with ``href``, or a bare path string (as the API has
    sent some links, and as the models read them)."""
    if isinstance(link, str):
        return link
    if isinstance(link, Mapping):
        href = link.get("href")
    else:
        href = getattr(link, "href", None)
    return href if isinstance(href, str) else None


_MESSAGE_COLLECTION = "transaction-messages"
"""The collection a message link points into; a path that ends there carries no id."""


def _last_segment(href: str) -> Optional[str]:
    """The last non-empty path segment of a full URL or a bare path, without its query or
    fragment, percent-decoded; None when the path has none or ends at the collection itself
    (``/transaction-messages/``). A trailing slash is ignored."""
    try:
        path = urlsplit(href).path
    except ValueError:
        return None
    segments = [segment for segment in path.split("/") if segment]
    if not segments or segments[-1] == _MESSAGE_COLLECTION:
        return None
    return unquote(segments[-1])


def _message_links(transaction: Any) -> List[Any]:
    """The ``_links.messages`` list of a transaction model or of its JSON (a dict)."""
    if isinstance(transaction, Mapping):
        links = transaction.get("_links")
    else:
        links = getattr(transaction, "links", None)
    if isinstance(links, Mapping):  # the JSON, and TransactionWebhookPayload's links
        messages = links.get("messages")
    else:
        messages = getattr(links, "messages", None)
    return list(messages) if isinstance(messages, (list, tuple)) else []


def message_ids(transaction: TransactionLike) -> List[str]:
    """The ids of a transaction's messages, in the order its ``_links.messages`` lists them.

    Each id is the last path segment of the link's ``href``, which can be a full URL or a bare path
    (a query string and a trailing slash are ignored, and the id is percent-decoded). A link with no
    readable id is left out without an error, so the result can hold fewer ids than
    ``_links.messages`` has links. Takes a ``Transaction``, a
    transaction webhook's ``event.payload`` (``TransactionWebhookPayload``), or the transaction's
    JSON as a dict. Nothing is sent to the API; to read the messages themselves, use
    ``client.transactions.messages(transaction)``.
    """
    ids: List[str] = []
    for link in _message_links(transaction):
        href = _href(link)
        message_id = _last_segment(href) if href else None
        if message_id:
            ids.append(message_id)
    return ids


@dataclass(frozen=True)
class ExpandedTransaction:
    """The resources ``expand=`` inlined on a transaction. A field is None when it was not asked
    for, or when the resource no longer exists (the card of a deleted card subscription, a card
    with no cardholder data).

    :ivar card: the transaction's card (``expand=["card"]``; needs ``cards:read``)
    :ivar card_subscription: its card subscription (``"cardSubscription"``; needs
        ``card-subscriptions:read``)
    :ivar cardholder: the card's cardholder (``"cardholder"``; needs ``cardholder:read``)
    """

    card: Optional[Card] = None
    card_subscription: Optional[CardSubscription] = None
    cardholder: Optional[Cardholder] = None


@dataclass(frozen=True)
class ExpandedCardSubscription:
    """The resources ``expand=`` inlined on a card subscription. A field is None when it was not
    asked for, or when the resource no longer exists.

    :ivar card: the subscription's card (``expand=["card"]``; needs ``cards:read``)
    :ivar cardholder: the card's cardholder (``"cardholder"``; needs ``cardholder:read``)
    """

    card: Optional[Card] = None
    cardholder: Optional[Cardholder] = None


@dataclass(frozen=True)
class ExpandedCard:
    """The resources ``expand=`` inlined on a card. The field is None when it was not asked for,
    or when the card has no cardholder data.

    :ivar cardholder: the card's cardholder (``expand=["cardholder"]``; needs ``cardholder:read``)
    """

    cardholder: Optional[Cardholder] = None


def _get(embedded: Any, name: str, model: Any) -> Any:
    value = getattr(embedded, name, None)
    return value if isinstance(value, model) else None


@overload
def expanded(resource: Transaction) -> ExpandedTransaction: ...


@overload
def expanded(resource: CardSubscription) -> ExpandedCardSubscription: ...


@overload
def expanded(resource: Card) -> ExpandedCard: ...


def expanded(
    resource: Union[Transaction, CardSubscription, Card],
) -> Union[ExpandedTransaction, ExpandedCardSubscription, ExpandedCard]:
    """The resources ``expand=`` inlined on ``resource``, as typed fields instead of
    ``resource.embedded``::

        transaction = client.transactions.get(transaction_id, expand=["card", "cardholder"])
        card = astrada.expanded(transaction).card  # a Card, or None

    For a ``Transaction``: ``card``, ``card_subscription`` and ``cardholder``; for a
    ``CardSubscription``: ``card`` and ``cardholder``; for a ``Card``: ``cardholder``. A field is
    None when it was not asked for, or when the resource no longer exists. Each expanded resource
    needs its own read scope (``cards:read``, ``card-subscriptions:read``, ``cardholder:read``).

    :raises TypeError: ``resource`` is not a ``Transaction``, ``CardSubscription`` or ``Card``
    """
    embedded = getattr(resource, "embedded", None)
    if isinstance(resource, Transaction):
        return ExpandedTransaction(
            card=_get(embedded, "card", Card),
            card_subscription=_get(embedded, "card_subscription", CardSubscription),
            cardholder=_get(embedded, "cardholder", Cardholder))
    if isinstance(resource, CardSubscription):
        return ExpandedCardSubscription(
            card=_get(embedded, "card", Card),
            cardholder=_get(embedded, "cardholder", Cardholder))
    if isinstance(resource, Card):
        return ExpandedCard(cardholder=_get(embedded, "cardholder", Cardholder))
    raise TypeError("expanded() takes a Transaction, CardSubscription or Card, got %s"
                    % type(resource).__name__)
