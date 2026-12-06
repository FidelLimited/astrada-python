"""GetTransactionMatch: get one match between a bank and a card transaction.

Request: GET /transaction-matches/{subaccountId}/{transactionMatchId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_transaction_match.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
match = client.transaction_matches.get(
    "00000000-0000-4000-8000-000000000001", "00000000-0000-4000-8000-000000000014"
)
print(match.confidence, match.card_transaction_id, match.bank_transaction_id)
# endregion sample
