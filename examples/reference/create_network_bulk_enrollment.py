"""CreateNetworkBulkEnrollment: request network bulk enrollment of a company's cards.

Request: POST /network-bulk-enrollments

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_network_bulk_enrollment.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
enrollment = client.network_bulk_enrollments.create({
    "subaccountId": "11111111-1111-4111-8111-111111111111",
    "network": "MASTERCARD",
    "bin": "55555555",
    "company": {"legalName": "Lumen Freight LLC"},
    "cardAdmin": {"name": "Avery Quinn", "email": "avery.quinn@lumenfreight.example"},
    "outreach": "self",
    "consent": {"accepted": True, "version": "kickoff-consent-v2"},
})
print(enrollment.id, enrollment.state)
# endregion sample
