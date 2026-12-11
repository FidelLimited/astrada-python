"""GetOpenNetworkBulkEnrollment: check for an open bulk enrollment request for a BIN.

Request: GET /network-bulk-enrollments/open

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_open_network_bulk_enrollment.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
status = client.network_bulk_enrollments.get_open(
    subaccount_id="11111111-1111-4111-8111-111111111111", network="MASTERCARD", bin="55555555"
)
print(status.open, status.state)
# endregion sample
