"""GetCard: get one card.

Request: GET /cards/{cardId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_card.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
card = client.cards.get("22222222-2222-4222-8222-222222222222")
print(card.network, card.last4digits)
# endregion sample
