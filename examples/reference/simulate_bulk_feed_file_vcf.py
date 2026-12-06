"""SimulateBulkFeedFileVcf: simulate a Visa VCF bulk feed file (sandbox only).

Request: POST /simulate/ingestion/vcf

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/simulate_bulk_feed_file_vcf.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.sandbox.simulate_bulk_feed_file_vcf(
    {"networkReference": "1_123_45_6789", "cardCount": 3, "transactionsPerCard": 1}
)
print("VCF file sent; its cards appear on the feed shortly")
# endregion sample
