"""LinkEnrolledCards: link a subaccount's enrolled cards to its bank accounts.

Request: POST /bank-accounts/link-enrolled-cards

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/link_enrolled_cards.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_accounts.link_enrolled_cards(
    {"subaccountId": "00000000-0000-4000-8000-000000000001"}
)
print(result.linked)
# endregion sample
