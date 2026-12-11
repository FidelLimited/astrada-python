"""DeleteWebhook: delete a webhook.

Request: DELETE /webhooks/{webhookId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/delete_webhook.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.webhooks.delete("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
print("Webhook deleted")
# endregion sample
