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
    "22222222-2222-4222-8222-222222222222",
    {
        "subaccountId": "11111111-1111-4111-8111-111111111111",
        "firstName": "Avery",
        "lastName": "Quinn",
        "email": "avery.quinn@lumenfreight.example",
    },
)
print(cardholder.email)
# endregion sample
