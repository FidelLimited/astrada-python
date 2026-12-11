"""ListCardVerifications: list a card's 3-D Secure verifications.

Request: GET /card-verifications/3ds

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_card_verifications.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.card_verifications.list(card_id="22222222-2222-4222-8222-222222222222")
for verification in page.items:
    print(verification.id, verification.state)
# endregion sample
