"""Recipe 5: list a subaccount's cards with their current state.

A card's state lives on its card subscription (active, pending, deactivated, expired, ...). A
card enrolled more than once has more than one subscription, so this reads every subscription
of the subaccount with its card embedded (one list, no call per card) and keeps one per card:
an active one first, then a pending one, else the newest.

Scopes: card-subscriptions:read, and cards:read for the embedded card.
Environment: sandbox or production.

Run it:  python examples/05-list-cards-with-state.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET, ASTRADA_ENVIRONMENT
         (sandbox or production, default sandbox), ASTRADA_SUBACCOUNT_ID.
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional

import astrada


# cookbook:start ranking
@dataclass
class CardRow:
    """One card, as your page shows it."""

    card_id: str
    # None when the subscription's card is missing or was deleted (its key is then missing from `_embedded`).
    last4: Optional[str]
    network: Optional[str]
    expiry: Optional[str]
    state: str
    subscription_id: str
    enrolled_at: str


def rank(state: str) -> int:
    """Higher wins when a card has several subscriptions. Other states, and states newer than
    this code, rank 0."""
    if state == "active":
        return 2
    if state == "pending":
        return 1
    return 0


def better(candidate: astrada.CardSubscription, current: astrada.CardSubscription) -> bool:
    by_state = rank(candidate.state) - rank(current.state)
    if by_state != 0:
        return by_state > 0
    return candidate.created_at > current.created_at


# cookbook:end ranking
# cookbook:start cards-with-state
def cards_with_state(client: astrada.Astrada, subaccount_id: str) -> List[CardRow]:
    """Every card of the subaccount with the state of its current subscription."""
    by_card: Dict[str, astrada.CardSubscription] = {}
    for subscription in client.card_subscriptions.list_all(
            subaccount_id=subaccount_id, expand=["card"], limit=100):
        current = by_card.get(str(subscription.card_id))
        if current is None or better(subscription, current):
            by_card[str(subscription.card_id)] = subscription
    rows = []
    for subscription in by_card.values():
        card = astrada.expanded(subscription).card  # None when it was not embedded
        rows.append(CardRow(
            card_id=str(subscription.card_id),
            last4=card.last4digits if card else None,
            network=card.network if card else None,
            expiry="%02d/%d" % (card.expiry_month, card.expiry_year) if card else None,
            state=subscription.state,
            subscription_id=str(subscription.id),
            enrolled_at=subscription.created_at.isoformat(),
        ))
    return rows
# cookbook:end cards-with-state


def client_from_env() -> astrada.Astrada:
    environment = os.environ.get("ASTRADA_ENVIRONMENT", "sandbox")
    if environment not in ("sandbox", "production"):
        raise SystemExit("ASTRADA_ENVIRONMENT must be sandbox or production")
    # Reads ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET.
    return astrada.Astrada(environment=environment)


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit("Set %s" % name)
    return value


def main() -> None:
    with client_from_env() as client:
        for row in cards_with_state(client, require_env("ASTRADA_SUBACCOUNT_ID")):
            print(row)


if __name__ == "__main__":
    main()
