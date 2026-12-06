"""RevokeEnrollmentLink: revoke an enrollment link so it can no longer be used.

Request: POST /enrollment-links/{linkId}/revoke

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/revoke_enrollment_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
link = client.enrollment_links.revoke("00000000-0000-4000-8000-000000000005")
print(link.state)
# endregion sample
