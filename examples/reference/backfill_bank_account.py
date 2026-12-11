"""BackfillBankAccount: match a bank account's past transactions over a date range.

Request: POST /bank-accounts/{bankAccountId}/backfill

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.
Needs the banking:admin scope.

Run it:  python examples/reference/backfill_bank_account.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_accounts.backfill(
    "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb",
    {"startDate": "2026-09-01", "endDate": "2026-11-30"},
)
print(result.transactions_processed, result.matches_found)
# endregion sample
