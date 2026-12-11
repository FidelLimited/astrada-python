"""RefreshBankAccountTransactions: ask the bank for a bank account's newest transactions.

Request: POST /bank-accounts/{bankAccountId}/transactions/refresh

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/refresh_bank_account_transactions.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_accounts.refresh_transactions(
    "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
)
print(result.requested_at)
# endregion sample
