"""DeleteBankAccount: delete a bank account.

Request: DELETE /bank-accounts/{bankAccountId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/delete_bank_account.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
client.bank_accounts.delete("00000000-0000-4000-8000-000000000011")
print("Bank account deleted")
# endregion sample
