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
    {"subaccountId": "11111111-1111-4111-8111-111111111111"}
)
print(result.linked)
# endregion sample
