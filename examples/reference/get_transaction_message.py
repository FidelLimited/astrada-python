"""GetTransactionMessage: get one transaction message from the card network.

Request: GET /transaction-messages/{transactionMessageId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_transaction_message.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
message = client.transaction_messages.get("99999999-9999-4999-8999-999999999999")
print(message.message_type, message.transaction_amount, message.transaction_currency)
# endregion sample
