"""ListWebhooks: list a subaccount's webhooks.

Request: GET /webhooks

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_webhooks.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.webhooks.list(subaccount_id="11111111-1111-4111-8111-111111111111")
for webhook in page.items:
    print(webhook.id, webhook.url, webhook.enabled)
# endregion sample
