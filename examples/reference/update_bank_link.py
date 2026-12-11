"""UpdateBankLink: mark a bank link completed.

Request: PATCH /bank-links/{bankLinkId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/update_bank_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
bank_link = client.bank_links.update("lumen-freight-bank-link-0001", {"state": "completed"})
print(bank_link.state)
# endregion sample
