"""ListCards: list a subaccount's cards.

Request: GET /cards

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_cards.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.cards.list(subaccount_id="11111111-1111-4111-8111-111111111111", limit=10)
for card in page.items:
    print(card.id, card.network, card.last4digits)
# endregion sample
