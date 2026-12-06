"""CreateBankLink: create a bank link and get its bank sign-in page.

Request: POST /bank-links

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_bank_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
bank_link = client.bank_links.create({
    "id": "lumen-freight-link-0001",
    "subaccountId": "00000000-0000-4000-8000-000000000001",
})
print(bank_link.hosted_link)
# endregion sample
