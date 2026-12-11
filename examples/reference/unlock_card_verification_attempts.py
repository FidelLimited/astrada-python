"""UnlockCardVerificationAttempts: unlock a card locked out after failed verification attempts.

Request: POST /card-verifications/unlock

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/unlock_card_verification_attempts.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
result = client.card_verifications.unlock_attempts(
    {"cardId": "22222222-2222-4222-8222-222222222222"}
)
print(result.unlocked)
# endregion sample
