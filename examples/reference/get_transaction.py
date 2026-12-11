"""GetTransaction: get one transaction.

Request: GET /transactions/{transactionId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_transaction.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
transaction = client.transactions.get("88888888-8888-4888-8888-888888888888")
print(
    transaction.status,
    transaction.transaction_hold_amount,
    transaction.transaction_currency,
)
# endregion sample
