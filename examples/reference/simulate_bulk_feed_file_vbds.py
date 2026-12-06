"""SimulateBulkFeedFileVbds: simulate a Visa VBDS bulk feed file (sandbox only).

Request: POST /simulate/ingestion/vbds

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/simulate_bulk_feed_file_vbds.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.sandbox.simulate_bulk_feed_file_vbds({
    "networkReference": "1_12345_67890_54321",
    "cardCount": 3,
    "transactionsPerCard": 1,
})
print("VBDS file sent; its cards appear on the feed shortly")
# endregion sample
