"""TriggerBankTransactionWebhooks: send the webhooks of chosen bank transactions again.

Request: POST /bank-transactions/{subaccountId}/webhooks

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/trigger_bank_transaction_webhooks.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_transactions.trigger_webhooks(
    "11111111-1111-4111-8111-111111111111",
    {
        "ids": ["dddddddd-dddd-4ddd-8ddd-dddddddddddd"],
        "webhooks": ["banktransaction.created"],
    },
)
print(result.emitted)
# endregion sample
