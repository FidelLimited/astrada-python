"""GetEnrollmentMethods: find out how a card with this BIN can be enrolled.

Request: POST /enrollment-methods

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/get_enrollment_methods.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
methods = client.enrollment_methods.get({"bin": "42424242"})
print(methods.available_enrollment_methods)
# endregion sample
