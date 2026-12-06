"""ListSubaccounts: list your subaccounts.

Request: GET /subaccounts

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_subaccounts.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.subaccounts.list(limit=10)
for subaccount in page.items:
    print(subaccount.id, subaccount.name)
# endregion sample
