"""UpdateCardSubscription: deactivate a card subscription.

Request: PATCH /card-subscriptions/{subscriptionId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/update_card_subscription.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
subscription = client.card_subscriptions.update(
    "33333333-3333-4333-8333-333333333333",
    {"state": "deactivated", "deactivationReason": "cardholder_offboarded"},
)
print(subscription.state)
# endregion sample
