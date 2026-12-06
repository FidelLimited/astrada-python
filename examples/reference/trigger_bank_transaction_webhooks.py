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
    "00000000-0000-4000-8000-000000000001",
    {
        "ids": ["00000000-0000-4000-8000-000000000013"],
        "webhooks": ["banktransaction.created"],
    },
)
print(result.emitted)
# endregion sample
