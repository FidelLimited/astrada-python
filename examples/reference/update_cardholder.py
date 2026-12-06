"""UpdateCardholder: set the cardholder details of a card.

Request: PATCH /cards/{cardId}/cardholder

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/update_cardholder.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
cardholder = client.cards.update_cardholder(
    "00000000-0000-4000-8000-000000000002",
    {
        "subaccountId": "00000000-0000-4000-8000-000000000001",
        "firstName": "Avery",
        "lastName": "Quinn",
        "email": "avery.quinn@lumenfreight.example",
    },
)
print(cardholder.email)
# endregion sample
