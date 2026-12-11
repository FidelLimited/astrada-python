"""GetBankTransaction: get one bank transaction.

Request: GET /bank-transactions/{subaccountId}/{transactionId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_bank_transaction.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
bank_transaction = client.bank_transactions.get(
    "11111111-1111-4111-8111-111111111111", "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
)
print(bank_transaction.amount, bank_transaction.currency, bank_transaction.description)
# endregion sample
