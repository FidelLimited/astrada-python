"""UpdateBankAccount: link cards to a bank account for transaction matching.

Request: PATCH /bank-accounts/{bankAccountId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/update_bank_account.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.bank_accounts.update(
    "00000000-0000-4000-8000-000000000011",
    {"cardIds": ["00000000-0000-4000-8000-000000000002"]},
)
print(result.card_ids)
# endregion sample
