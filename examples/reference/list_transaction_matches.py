"""ListTransactionMatches: list a subaccount's matches between bank and card transactions.

Request: GET /transaction-matches/{subaccountId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_transaction_matches.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.transaction_matches.list("00000000-0000-4000-8000-000000000001", limit=10)
for match in page.items:
    print(match.id, match.confidence)
# endregion sample
