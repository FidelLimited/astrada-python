"""CreateWebhook: create a webhook for a subaccount's transaction events.

Request: POST /webhooks

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_webhook.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
webhook = client.webhooks.create({
    "url": "https://lumenfreight.example/astrada/webhooks",
    "eventTypes": ["transaction.created", "transaction.updated"],
    "subaccountId": "11111111-1111-4111-8111-111111111111",
})
print(webhook.id)  # store webhook.secret too: it is returned only once
# endregion sample
