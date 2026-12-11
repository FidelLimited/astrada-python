"""DeleteNetworkBulkFeed: delete a network bulk feed (sandbox only).

Request: DELETE /network-bulk-feeds/{networkBulkFeedId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/delete_network_bulk_feed.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.sandbox.delete_network_bulk_feed("66666666-6666-4666-8666-666666666666")
print("Network bulk feed deleted")
# endregion sample
