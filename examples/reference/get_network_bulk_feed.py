"""GetNetworkBulkFeed: get one network bulk feed.

Request: GET /network-bulk-feeds/{networkBulkFeedId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_network_bulk_feed.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
feed = client.network_bulk_feeds.get("66666666-6666-4666-8666-666666666666")
print(feed.network, feed.state)
# endregion sample
