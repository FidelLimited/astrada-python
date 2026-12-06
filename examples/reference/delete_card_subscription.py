"""DeleteCardSubscription: delete a card subscription (sandbox only).

Request: DELETE /card-subscriptions/{subscriptionId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/delete_card_subscription.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.sandbox.delete_card_subscription("00000000-0000-4000-8000-000000000003")
print("Card subscription deleted")
# endregion sample
