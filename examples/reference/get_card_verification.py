"""GetCardVerification: get one 3-D Secure verification.

Request: GET /card-verifications/3ds/{verificationId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_card_verification.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
verification = client.card_verifications.get("44444444-4444-4444-8444-444444444444")
print(verification.state)
# endregion sample
