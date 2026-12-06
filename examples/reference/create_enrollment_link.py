"""CreateEnrollmentLink: create an enrollment link for one cardholder.

Request: POST /enrollment-links

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_enrollment_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
link = client.enrollment_links.create({
    "subaccountId": "00000000-0000-4000-8000-000000000001",
    "kind": "cardholder",
    "customerReferenceId": "00000000-0000-4000-8000-000000000016",
    "organizationName": "Lumen Freight",
    "platformName": "Northwind Travel",
})
print(link.url)
# endregion sample
