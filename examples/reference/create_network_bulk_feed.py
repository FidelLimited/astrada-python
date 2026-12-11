"""CreateNetworkBulkFeed: create a network bulk feed for a company's Visa cards.

Request: POST /network-bulk-feeds

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_network_bulk_feed.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
feed = client.network_bulk_feeds.create({
    "network": "VISA",
    "networkReference": "1_123_45_6789",
    "subaccountId": "11111111-1111-4111-8111-111111111111",
})
print(feed.id, feed.state)
# endregion sample
