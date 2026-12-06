"""RunBankAccountMaintenance: run the bank account maintenance pass for a subaccount.

Request: POST /bank-accounts/maintenance

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/run_bank_account_maintenance.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_accounts.run_maintenance(
    {"subaccountId": "00000000-0000-4000-8000-000000000001"}
)
print(result.linked)
# endregion sample
