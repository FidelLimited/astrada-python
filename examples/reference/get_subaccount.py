"""GetSubaccount: get one subaccount.

Request: GET /subaccounts/{subaccountId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_subaccount.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
subaccount = client.subaccounts.get("11111111-1111-4111-8111-111111111111")
print(subaccount.name)
# endregion sample
