"""RefreshBankAccount: get a new bank sign-in link for a bank account.

Request: POST /bank-accounts/{bankAccountId}/refresh

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/refresh_bank_account.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_accounts.refresh("00000000-0000-4000-8000-000000000011")
print(result.hosted_link)
# endregion sample
