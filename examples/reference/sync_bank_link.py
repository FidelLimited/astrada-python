"""SyncBankLink: sync a bank link's transactions now.

Request: POST /bank-links/{bankLinkId}/sync

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/sync_bank_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_links.sync(
    "lumen-freight-bank-link-0001", {"webhooks": ["banktransaction.created"]}
)
print(result.message)
# endregion sample
