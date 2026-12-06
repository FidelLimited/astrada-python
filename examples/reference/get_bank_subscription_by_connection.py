"""GetBankSubscriptionByConnection: get the bank subscription of a provider connection.

Request: GET /bank-subscriptions/by-connection/{connectionId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/get_bank_subscription_by_connection.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
bank_subscription = client.bank_subscriptions.get_by_connection("conn_sample_0001")
print(bank_subscription.id, bank_subscription.state)
# endregion sample
