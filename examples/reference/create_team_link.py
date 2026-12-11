"""CreateTeamLink: create a team enrollment link that a whole team can use.

Request: POST /subaccounts/{subaccountId}/team-link

The part between the region markers is the Python SDK sample on this operation's page of
the API reference (docs.astrada.co/reference). The ids in it are samples.

Run it:  python examples/reference/create_team_link.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET (sandbox).
"""

# region sample
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
team_link = client.enrollment_links.create_team_link(
    "11111111-1111-4111-8111-111111111111"
)
print(team_link.url)
# endregion sample
