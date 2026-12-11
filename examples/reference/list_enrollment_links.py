"""ListEnrollmentLinks: list a subaccount's enrollment links.

Request: GET /enrollment-links

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/list_enrollment_links.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
page = client.enrollment_links.list(
    subaccount_id="11111111-1111-4111-8111-111111111111", limit=10
)
for link in page.items:
    print(link.id, link.kind, link.state)
# endregion sample
