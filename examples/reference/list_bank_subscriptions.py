"""ListBankSubscriptions: list a subaccount's bank subscriptions.

Request: GET /bank-subscriptions

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/list_bank_subscriptions.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.bank_subscriptions.list(
    subaccount_id="00000000-0000-4000-8000-000000000001", limit=10
)
for bank_subscription in page.items:
    print(
    bank_subscription.id, bank_subscription.institution_name, bank_subscription.state
)
# endregion sample
