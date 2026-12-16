"""Recipe 4: give the browser enrollment SDK a token for one signed-in user's subaccount.

The Unified Enrollment SDK v2 in your page asks your backend for a token (its getAccessToken
option). This is that backend route. It:
- answers only a signed-in user, and only for a subaccount that user owns in your database;
- mints a new token each time with your SDK client: the separate client id and secret Astrada
  gives you for the browser. Never hand the browser a token of your backend API client: that
  token carries every scope your backend holds, writes included;
- refuses to return a token that carries a scope outside ALLOWED_SCOPES;
- answers the token as plain text, with Cache-Control: no-store.

Know what the token can do: it is not tied to one subaccount. For its few minutes it works on
every subaccount of your account, within the SDK client's scopes. The check that the user owns
the subaccount happens here, on your server, and a user who copies the token can call the API
with it until it expires. When one subaccount must be the limit, send an enrollment link
instead (client.enrollment_links.create), which opens one subaccount only.

Your page (not run here):

  UnifiedEnrollmentSdk.open({
    subaccountId,                 // the same id the page sends below
    companyName: 'Northwind Travel',
    getAccessToken: async () => {
      const response = await fetch('/your-backend/astrada-sdk-token?subaccountId=' + encodeURIComponent(subaccountId));
      if (!response.ok) throw new Error('the token route answered ' + response.status);
      return response.text();
    },
    persona: 'cardholder',
  });

Scopes: the SDK client needs the browser's scopes only (ALLOWED_SCOPES below). The backend
client needs none for this route.
Environment: sandbox or production. Self sign-up sandbox accounts have one client for both
uses, so there leave ALLOWED_SCOPES out (see allowed_scopes_for below); never in production.

Run it:  python examples/04-browser-token-for-enrollment.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET (your backend client),
         ASTRADA_SDK_CLIENT_ID, ASTRADA_SDK_CLIENT_SECRET (your SDK client),
         ASTRADA_ENVIRONMENT (sandbox or production, default sandbox), PORT (default 3000),
         and ASTRADA_SELF_SIGNUP_SANDBOX=true only on a self sign-up sandbox account.
"""

import os
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Optional, Protocol, Sequence, Type
from urllib.parse import parse_qs, urlsplit

import astrada

# cookbook:start inputs
ALLOWED_SCOPES: Sequence[str] = (
    "subaccounts:read",
    "card-subscriptions:read",
    "card-subscriptions:create",
    "card-subscriptions:write",  # only until Astrada has switched your SDK client to :create
    "card-verifications:read",
    "card-verifications:write",
    "enrollment-methods:write",
    "network-bulk-enrollments:write",
    "banking:read",
    "banking:write",
)
"""The scopes the browser calls need: card enrollment and bank sign-in. Drop the two banking
scopes if you do not offer bank sign-in, and ask Astrada to remove any scope your SDK client holds
beyond this list. Never banking:admin or webhooks:write."""


class Sessions(Protocol):
    """Your login and your table of who owns which subaccount."""

    def user_of(self, request: BaseHTTPRequestHandler) -> Optional[str]:
        """The signed-in user of this request, or None."""

    def owns(self, user_id: str, subaccount_id: str) -> bool:
        """True when your database says this user may use this subaccount."""


@dataclass
class SdkClient:
    """The SDK client's credentials, and the scopes its token may carry (None: not checked)."""

    client_id: str
    client_secret: str
    allowed_scopes: Optional[Sequence[str]]


# cookbook:end inputs
# cookbook:start token-route
def sdk_token_route(
    client: astrada.Astrada, sdk_client: SdkClient, sessions: Sessions
) -> Type[BaseHTTPRequestHandler]:
    """The token route, ``GET /your-backend/astrada-sdk-token?subaccountId=...``."""

    class SdkTokenRoute(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self._answered = False
            url = urlsplit(self.path)
            if url.path != "/your-backend/astrada-sdk-token":
                self._answer(404)
                return
            try:
                user_id = sessions.user_of(self)
                if user_id is None:
                    self._answer(401)
                    return
                subaccount_id = (parse_qs(url.query).get("subaccountId") or [""])[0]
                if not subaccount_id or not sessions.owns(user_id, subaccount_id):
                    self._answer(403)
                    return
                # A new token on every call: the browser SDK asks again after a 401, and a cached
                # token would be the one Astrada just refused.
                token = client.mint_sdk_access_token(
                    sdk_client.client_id, sdk_client.client_secret, sdk_client.allowed_scopes)
                self._answer(200, token)
            except astrada.UnexpectedScopesError as error:
                # The SDK client holds a scope the browser must not get. Nothing was handed out.
                print("SDK client has extra scopes; ask Astrada to remove them:", error)
                self._answer_unless_sent(502)
            except Exception as error:
                print("could not mint the SDK token", type(error).__name__, error)
                self._answer_unless_sent(502)

        def _answer_unless_sent(self, status: int) -> None:
            # Once an answer has started (the token was being written when the browser went
            # away), a second one would fail too: close the connection instead.
            if self._answered:
                self.close_connection = True
            else:
                self._answer(status)

        _answered = False

        def _answer(self, status: int, text: str = "") -> None:
            data = text.encode("utf-8")
            self._answered = True
            self.send_response(status)
            if text:
                self.send_header("Content-Type", "text/plain")
                self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, format: str, *args: Any) -> None:
            return None  # quiet; log the way your app does

    return SdkTokenRoute
# cookbook:end token-route


# cookbook:start scopes-for-environment
def allowed_scopes_for(environment: str, self_sign_up_sandbox: bool) -> Optional[Sequence[str]]:
    """The scopes to check: all of ALLOWED_SCOPES, except on a self sign-up sandbox account."""
    if environment == "sandbox" and self_sign_up_sandbox:
        return None
    return ALLOWED_SCOPES
# cookbook:end scopes-for-environment


class NobodySessions:
    """Replace with your own login and ownership table. Until you do, this refuses everyone, so
    the route never hands a token to an anonymous caller."""

    def user_of(self, request: BaseHTTPRequestHandler) -> Optional[str]:
        return None

    def owns(self, user_id: str, subaccount_id: str) -> bool:
        return False


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit("Set %s" % name)
    return value


def main() -> None:
    environment = os.environ.get("ASTRADA_ENVIRONMENT", "sandbox")
    if environment not in ("sandbox", "production"):
        raise SystemExit("ASTRADA_ENVIRONMENT must be sandbox or production")
    # Reads ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET.
    client = astrada.Astrada(environment=environment)
    sdk_client = SdkClient(
        require_env("ASTRADA_SDK_CLIENT_ID"),
        require_env("ASTRADA_SDK_CLIENT_SECRET"),
        allowed_scopes_for(environment, os.environ.get("ASTRADA_SELF_SIGNUP_SANDBOX") == "true"),
    )
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("", port), sdk_token_route(client, sdk_client, NobodySessions()))
    print("Token route on http://localhost:%d/your-backend/astrada-sdk-token" % port)
    server.serve_forever()


if __name__ == "__main__":
    main()
