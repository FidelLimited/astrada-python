"""LookupBin: look up a card's issuer, network and type from its BIN.

Request: GET /bin-lookup

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/lookup_bin.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
# A BIN is the first 6 to 11 digits of a card number; send more for a closer match.
bin_info = client.bin_lookup.lookup("424242")
print(bin_info.network, bin_info.issuer_name)
# endregion sample
