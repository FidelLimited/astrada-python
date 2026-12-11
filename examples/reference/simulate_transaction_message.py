"""SimulateTransactionMessage: simulate the settlement of an earlier transaction (sandbox only).

Request: POST /simulate/transactions/{transactionId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/simulate_transaction_message.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
accepted = client.sandbox.simulate_transaction_message(
    "88888888-8888-4888-8888-888888888888",
    {"type": "settlement", "amount": 4500},  # minor units: 45.00
)
print(accepted.message_id)
# endregion sample
