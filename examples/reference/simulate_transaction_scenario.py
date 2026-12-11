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
    "cardId": "22222222-2222-4222-8222-222222222222",
    "subaccountId": "11111111-1111-4111-8111-111111111111",
    "amount": 1500,  # minor units: 15.00
    "currency": "USD",
})
print(result.network, len(result.transactions))
# endregion sample
