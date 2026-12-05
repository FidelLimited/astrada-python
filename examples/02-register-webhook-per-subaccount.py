"""Recipe 2: register one webhook per subaccount, before anything happens on it.

Each subaccount gets its own webhook, at a URL with the subaccount id in its path, so your
receiver (recipe 1) knows which secret to check a delivery with. Astrada returns a webhook's
secret only once, when the webhook is created, so this saves it at once. Run it right after you
create a subaccount (recipe 3), before any card is enrolled on it: an event that happens while
a subaccount has no webhook is not delivered later.

Running it again is safe. It keeps the webhook whose secret you hold, updates its event types
if they changed, makes a new one if you hold no secret (say a crash came between the create
and the save), and deletes any other webhook at the same URL, since your receiver would refuse
that webhook's deliveries. Webhooks of the subaccount at other URLs are left alone.

Scopes: webhooks:read, webhooks:write.
Environment: sandbox or production.

Run it:  python examples/02-register-webhook-per-subaccount.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET, ASTRADA_ENVIRONMENT
         (sandbox or production, default sandbox), ASTRADA_SUBACCOUNT_ID, and
         WEBHOOK_BASE_URL (your receiver's public https address, such as
         https://hooks.northwind.example).
"""

import json
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol
from urllib.parse import quote

import astrada

# cookbook:start registrations
EVENT_TYPES: List[str] = [
    "cardsubscription.created",
    "cardsubscription.updated",
    "transaction.created",
    "transaction.updated",
]
"""The events this app wants. Add the ones you handle; the worker in recipe 1 logs the rest."""


@dataclass
class Registration:
    webhook_id: str
    secret: str


class WebhookRegistrations(Protocol):
    """Where you keep each subaccount's webhook id and secret (a table in your database)."""

    def get(self, subaccount_id: str) -> Optional[Registration]: ...

    def save(self, subaccount_id: str, registration: Registration) -> None: ...


def webhook_url_for(receiver_base_url: str, subaccount_id: str) -> str:
    """The URL of a subaccount's webhook: recipe 1 reads the subaccount id back from the path."""
    return "%s/astrada/webhooks/%s" % (receiver_base_url.rstrip("/"), quote(subaccount_id, safe=""))


@dataclass
class EnsureWebhookResult:
    """What ensure_webhook did."""

    webhook_id: str = ""
    created: bool = False
    updated: bool = False
    deleted: List[str] = field(default_factory=list)


# cookbook:end registrations
# cookbook:start ensure-webhook
def ensure_webhook(
    client: astrada.Astrada,
    registrations: WebhookRegistrations,
    subaccount_id: str,
    receiver_base_url: str,
    event_types: Optional[List[str]] = None,
) -> EnsureWebhookResult:
    """Makes sure the subaccount has exactly one webhook at your URL, and that you hold its secret."""
    wanted = list(event_types or EVENT_TYPES)
    url = webhook_url_for(receiver_base_url, subaccount_id)
    saved = registrations.get(subaccount_id)

    # Every webhook of this subaccount at your URL, across all pages.
    at_our_url = [webhook for webhook in client.webhooks.list_all(subaccount_id=subaccount_id)
                  if webhook.url == url]

    result = EnsureWebhookResult()
    kept = next((webhook for webhook in at_our_url
                 if saved is not None and str(webhook.id) == saved.webhook_id), None)
    if kept is None:
        # No webhook whose secret you hold: make one, and save its secret before anything else.
        # The SDK retries this create under one Idempotency-Key, so a lost answer does not make two.
        created = client.webhooks.create({
            "url": url,
            "subaccountId": subaccount_id,
            "eventTypes": wanted,
            "enabled": True,
            "description": "Northwind Travel receiver",
        })
        registrations.save(subaccount_id, Registration(str(created.id), created.secret))
        result.webhook_id = str(created.id)
        result.created = True
    else:
        result.webhook_id = str(kept.id)
        if sorted(kept.event_types) != sorted(wanted):
            client.webhooks.update(kept.id, {"eventTypes": wanted})
            result.updated = True

    # Any other webhook at your URL signs with a secret you do not hold, so recipe 1 would answer
    # its deliveries with 400. Delete it, after the one you keep exists.
    for webhook in at_our_url:
        if str(webhook.id) != result.webhook_id:
            client.webhooks.delete(webhook.id)
            result.deleted.append(str(webhook.id))
    return result
# cookbook:end ensure-webhook


DEMO_REGISTRATIONS_FILE = ".astrada-webhooks.json"
"""The demo's store: a local file that only you can read (recipe 1's demo reads it too)."""


class DemoRegistrations:
    """A file for the demo, so a second run finds the webhook it made. It holds secrets: keep it
    out of git. Your app keeps these in its database, next to the subaccount."""

    def _read(self) -> Dict[str, Dict[str, str]]:
        try:
            with open(DEMO_REGISTRATIONS_FILE, encoding="utf-8") as saved:
                data: Dict[str, Dict[str, str]] = json.load(saved)
                return data
        except FileNotFoundError:
            return {}

    def get(self, subaccount_id: str) -> Optional[Registration]:
        entry = self._read().get(subaccount_id)
        return None if entry is None else Registration(entry["webhookId"], entry["secret"])

    def save(self, subaccount_id: str, registration: Registration) -> None:
        everything = self._read()
        everything[subaccount_id] = {"webhookId": registration.webhook_id, "secret": registration.secret}
        # Write a new file readable by you only (0o600), then rename it over the old one, so the
        # mode holds even when the file was there before with wider access.
        temporary = DEMO_REGISTRATIONS_FILE + ".tmp"
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.chmod(temporary, 0o600)  # in case an earlier .tmp was left with another mode
        with os.fdopen(descriptor, "w", encoding="utf-8") as out:
            json.dump(everything, out, indent=2)
        os.replace(temporary, DEMO_REGISTRATIONS_FILE)


def client_from_env() -> astrada.Astrada:
    environment = os.environ.get("ASTRADA_ENVIRONMENT", "sandbox")
    if environment not in ("sandbox", "production"):
        raise SystemExit("ASTRADA_ENVIRONMENT must be sandbox or production")
    # Reads ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET.
    return astrada.Astrada(environment=environment)


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit("Set %s" % name)
    return value


def main() -> None:
    with client_from_env() as client:
        result = ensure_webhook(client, DemoRegistrations(), require_env("ASTRADA_SUBACCOUNT_ID"),
                                require_env("WEBHOOK_BASE_URL"))
    print(result)  # never the secret: it is a credential


if __name__ == "__main__":
    main()
