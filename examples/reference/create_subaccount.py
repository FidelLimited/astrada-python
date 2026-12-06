"""CreateSubaccount: create a subaccount for one of your customers.

Request: POST /subaccounts

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_subaccount.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
subaccount = client.subaccounts.create({
    "name": "Lumen Freight",
    "configurations": {
        "VISA": {"countries": ["USA"]},
        "MASTERCARD": {"countries": ["USA"]},
    },
})
print(subaccount.id)
# endregion sample
