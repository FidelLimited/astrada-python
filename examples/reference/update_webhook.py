"""UpdateWebhook: change the events a webhook receives.

Request: PATCH /webhooks/{webhookId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/update_webhook.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
webhook = client.webhooks.update(
    "00000000-0000-4000-8000-000000000010",
    {"eventTypes": ["transaction.created", "cardsubscription.updated"]},
)
print(webhook.event_types)
# endregion sample
