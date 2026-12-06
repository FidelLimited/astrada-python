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
feed = client.network_bulk_feeds.get("00000000-0000-4000-8000-000000000007")
print(feed.network, feed.state)
# endregion sample
