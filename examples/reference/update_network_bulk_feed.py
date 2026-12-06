"""UpdateNetworkBulkFeed: set the date a network bulk feed's transactions start from.

Request: PATCH /network-bulk-feeds/{networkBulkFeedId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/update_network_bulk_feed.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
feed = client.network_bulk_feeds.update(
    "00000000-0000-4000-8000-000000000007", {"transactionStartDate": "2026-07-01"}
)
print(feed.transaction_start_date)
# endregion sample
