"""ListCardSubscriptions: list a subaccount's card subscriptions.

Request: GET /card-subscriptions

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_card_subscriptions.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.card_subscriptions.list(
    subaccount_id="00000000-0000-4000-8000-000000000001", state="active", limit=10
)
for subscription in page.items:
    print(subscription.id, subscription.state)
# endregion sample
