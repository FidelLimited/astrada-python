"""ListBankLinks: list a subaccount's bank links.

Request: GET /bank-links

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_bank_links.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.bank_links.list(
    subaccount_id="00000000-0000-4000-8000-000000000001", limit=10
)
for bank_link in page.items:
    print(bank_link.id, bank_link.state)
# endregion sample
