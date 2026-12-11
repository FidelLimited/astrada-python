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
    "id": "lumen-freight-bank-link-0001",
    "subaccountId": "11111111-1111-4111-8111-111111111111",
})
print(bank_link.hosted_link)
# endregion sample
