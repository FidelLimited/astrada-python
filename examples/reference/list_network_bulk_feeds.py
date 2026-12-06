"""ListNetworkBulkFeeds: list a subaccount's network bulk feeds.

Request: GET /network-bulk-feeds

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_network_bulk_feeds.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.network_bulk_feeds.list(
    subaccount_id="00000000-0000-4000-8000-000000000001", limit=10
)
for feed in page.items:
    print(feed.id, feed.network, feed.state)
# endregion sample
