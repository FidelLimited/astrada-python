"""SimulateTransactionScenario: simulate a whole purchase on a card (sandbox only).

Request: POST /simulate/transaction/scenario

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/simulate_transaction_scenario.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.sandbox.simulate_transaction_scenario({
    "scenario": "simple_purchase",
    "cardId": "00000000-0000-4000-8000-000000000002",
    "subaccountId": "00000000-0000-4000-8000-000000000001",
    "amount": 1500,  # minor units: 15.00
    "currency": "USD",
})
print(result.network, len(result.transactions))
# endregion sample
