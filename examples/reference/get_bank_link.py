"""GetBankLink: get one bank link.

Request: GET /bank-links/{bankLinkId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_bank_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
bank_link = client.bank_links.get("lumen-freight-bank-link-0001")
print(bank_link.state)
# endregion sample
