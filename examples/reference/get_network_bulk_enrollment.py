"""GetNetworkBulkEnrollment: get one network bulk enrollment request.

Request: GET /network-bulk-enrollments/{networkBulkEnrollmentId}

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_network_bulk_enrollment.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
enrollment = client.network_bulk_enrollments.get("00000000-0000-4000-8000-000000000006")
print(enrollment.state)
# endregion sample
