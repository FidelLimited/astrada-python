"""CreateNetworkBulkConfirmation: confirm a company's cards for network bulk enrollment.

Request: POST /network-bulk-confirmations

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_network_bulk_confirmation.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
confirmation = client.network_bulk_enrollments.create_confirmation({
    "requestId": "ffffffff-ffff-4fff-8fff-ffffffffffff",
    "subaccountId": "11111111-1111-4111-8111-111111111111",
    "network": "MASTERCARD",
    "bin": "55555555",
    "grade": "high",
    "company": {"legalName": "Lumen Freight LLC"},
    "cardAdmin": {"name": "Avery Quinn", "email": "avery.quinn@lumenfreight.example"},
})
print(confirmation.id, confirmation.state)
# endregion sample
