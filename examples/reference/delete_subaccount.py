"""DeleteSubaccount: delete a subaccount and everything under it (sandbox only).

Request: DELETE /subaccounts/{subaccountId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/delete_subaccount.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.sandbox.delete_subaccount("00000000-0000-4000-8000-000000000001")
print("Subaccount deleted")
# endregion sample
