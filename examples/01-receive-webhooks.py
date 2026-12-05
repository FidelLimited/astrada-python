"""Recipe 1: receive Astrada webhooks, check they come from Astrada, and skip repeats.

An HTTP endpoint for webhook deliveries. Each delivery is checked against the secret of the
webhook it was sent for, put on your queue unless its delivery id was seen before, recorded by
that id, and answered with 204 straight away. A worker takes the events off the queue and does
the work after the answer.

Scopes: none. Receiving a delivery makes no API call. (Registering the webhook needs
webhooks:write: see 02-register-webhook-per-subaccount.py.)
Environment: sandbox or production. A delivery does not say which; the secret it was signed with
does, so use the secrets of the environment you registered in.

Run it:  python examples/01-receive-webhooks.py
Needs:   PORT (default 3000). The demo reads the webhook secrets from .astrada-webhooks.json, the
         file recipe 2's demo writes; your app reads them from where it saved them. No API
         credentials: checking a delivery needs only its webhook's secret.
"""

import json
import os
import threading
from dataclasses import dataclass
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Mapping, Optional, Protocol, Type

import astrada


# cookbook:start job-types
@dataclass
class WebhookJob:
    """One verified event, as it waits on your queue."""

    subaccount_id: str
    event: "astrada.WebhookEvent[Any]"


@dataclass
class KeptDelivery:
    """A delivery signed by Astrada that the SDK could not read. Kept for a person to look at."""

    subaccount_id: str
    body: bytes
    headers: Dict[str, str]
    reason: str


# cookbook:end job-types
# cookbook:start stores
class ReceiverStores(Protocol):
    """What the receiver needs from your app. Replace each with your database, cache or queue."""

    def secret_for(self, subaccount_id: str) -> Optional[str]:
        """The secret of the webhook you registered for this subaccount (recipe 2 saves it)."""

    def seen(self, delivery_id: str) -> bool:
        """Whether this delivery id was recorded before (by remember)."""

    def remember(self, delivery_id: str) -> None:
        """Records a delivery id, after its event is on your queue. Keep ids for 2 days: Astrada
        stops retrying a delivery a little over a day after the first attempt."""

    def enqueue(self, job: WebhookJob) -> None:
        """Puts a verified event on your queue."""

    def keep(self, kept: KeptDelivery) -> None:
        """Keeps a signed delivery the SDK could not read."""
# cookbook:end stores


DELIVERY_PREFIX = "/astrada/webhooks/"
"""The path each webhook is registered at: one per subaccount, so the path picks the secret."""

MAX_BODY_BYTES = 1024 * 1024
"""The largest body read. Anyone can call this URL, and the body is held in memory until its
signature is checked, so refuse a bigger one (413) instead of holding whatever is sent."""


# cookbook:start receive
def receive_delivery(
    stores: ReceiverStores, subaccount_id: str, body: bytes, headers: Mapping[str, str]
) -> int:
    """Checks one delivery and returns the status to answer with. Raises when the delivery should
    be sent again (your store or queue failed): answer 500 then."""
    secret = stores.secret_for(subaccount_id)
    if secret is None:
        # Not a webhook you registered (or its secret is missing from your store). Any answer
        # outside 2xx makes Astrada send a real delivery again later, after you fix the store.
        return 404

    plain_headers = {name.lower(): value for name, value in headers.items()}
    try:
        # The signature is checked on the raw bytes, before anything parses them.
        event = astrada.verify_webhook(body, plain_headers, secret)
    except astrada.WebhookEventTypeMismatchError as mismatch:
        # Signed by Astrada, but its body does not fit its type. A retry would send the same
        # bytes, so keep it and answer 2xx. After the 2xx Astrada will not send it again: if
        # keeping it fails, this raises and the delivery gets a 500 instead.
        stores.keep(KeptDelivery(subaccount_id, body, plain_headers, str(mismatch)))
        return 204
    except astrada.WebhookNotJsonError as not_json:
        # Signed by Astrada, but the body is not JSON. Also a WebhookVerificationError, so it is
        # caught first. A retry would send the same bytes: keep it and answer 2xx, as above.
        stores.keep(KeptDelivery(subaccount_id, body, plain_headers, str(not_json)))
        return 204
    except astrada.WebhookVerificationError:
        # Cannot be trusted: a bad or missing signature, or a timestamp outside five minutes.
        return 400
    if event.unreadable:
        # Signed by Astrada, but this SDK cannot read the body (often an SDK older than the
        # event). Keep it, as above, and answer 2xx.
        reason = "unreadable at %s: %s" % (event.unreadable_field, event.unreadable_problem)
        stores.keep(KeptDelivery(subaccount_id, body, plain_headers, reason))
        return 204

    # A delivery that is retried keeps its id. Skip one you have already queued.
    if stores.seen(event.id):
        return 204
    # Queue first, then record the id. A crash between the two queues the retry again: an
    # occasional duplicate job, which the worker handles (each write is safe to repeat). The other
    # order would lose the event: the retry would find the id recorded and be skipped. To have no
    # duplicates at all, record the id and the job in one database transaction (an outbox).
    # If either step raises, the delivery gets a 500 and Astrada sends it again.
    stores.enqueue(WebhookJob(subaccount_id, event))
    stores.remember(event.id)
    # Answer now. The work happens in the worker, after this answer.
    return 204
# cookbook:end receive


def webhook_endpoint(stores: ReceiverStores) -> Type[BaseHTTPRequestHandler]:
    """The request handler for your HTTP server. Every delivery gets an answer."""

    class WebhookEndpoint(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            if not self.path.startswith(DELIVERY_PREFIX) or "/" in self.path[len(DELIVERY_PREFIX):]:
                self._answer(404)
                return
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = -1
            if length < 0:
                # Not a byte count: never read(-1), which would read until the client closes.
                self.close_connection = True
                self._answer(400)
                return
            if length > MAX_BODY_BYTES:
                # Answer at once and close, without reading the body at all.
                self.close_connection = True
                self._answer(413)
                return
            try:
                body = self.rfile.read(length)
                status = receive_delivery(
                    stores, self.path[len(DELIVERY_PREFIX):], body, dict(self.headers.items()))
            except Exception as error:
                # Your store or queue failed, or the client went away mid-body: 500, so Astrada
                # sends it again.
                print("webhook delivery not taken", type(error).__name__)
                status = 500
            self._answer(status)

        def _answer(self, status: int) -> None:
            self.send_response(status)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, format: str, *args: Any) -> None:
            return None  # quiet; log the way your app does

    return WebhookEndpoint


# cookbook:start transaction-table
TransactionTable = Dict[str, Dict[str, Any]]
"""The newest copy of each transaction your app has seen, by transaction id."""


# cookbook:end transaction-table
# cookbook:start worker
def work(job: WebhookJob, transactions: TransactionTable) -> None:
    """The worker: does the work for one event, after the delivery was answered. Events can
    arrive in any order, and an event can be queued again after a crash, so each write here is
    safe to repeat."""
    event = job.event
    transaction = event.data
    if event.type in ("transaction.created", "transaction.updated") and isinstance(
            transaction, astrada.Transaction):
        known = transactions.get(str(transaction.id))
        # Keep the newest copy: an older update that arrives late must not overwrite a newer one.
        updated_at: datetime = transaction.updated_at
        if known is not None and known["updated_at"] >= updated_at:
            return
        transactions[str(transaction.id)] = {
            "status": transaction.status,
            "amount": transaction.transaction_hold_amount,
            "currency": transaction.transaction_currency,
            "updated_at": updated_at,
        }
        return
    if event.type == "cardsubscription.created":
        print("card enrolled on subaccount", job.subaccount_id, event.data)
        return
    # Every other type, including types newer than this SDK: log it, or route it to its own worker.
    print("event", event.type, event.id)
# cookbook:end worker


class DemoStores:
    """In-memory stores for the demo. In production, each is your database or queue."""

    def __init__(self, transactions: TransactionTable) -> None:
        self.seen_ids: set[str] = set()
        self.lock = threading.Lock()
        # Duplicate jobs are expected (recipe 1 queues before it records), and two workers could
        # read and write one transaction at once: the worker's read-then-write runs under a lock.
        self.work_lock = threading.Lock()
        self.transactions = transactions

    def secret_for(self, subaccount_id: str) -> Optional[str]:
        # Reads the file on every delivery to keep the demo short. Your app keeps the secrets in
        # its database or a cache, not a file read per request.
        try:
            with open(".astrada-webhooks.json", encoding="utf-8") as saved:
                secret = json.load(saved).get(subaccount_id, {}).get("secret")
        except FileNotFoundError:
            return None
        return secret if isinstance(secret, str) else None

    def seen(self, delivery_id: str) -> bool:
        with self.lock:
            return delivery_id in self.seen_ids

    def remember(self, delivery_id: str) -> None:
        with self.lock:
            self.seen_ids.add(delivery_id)

    def enqueue(self, job: WebhookJob) -> None:
        # A real queue runs the worker in another process. Here it runs after the answer is sent.
        threading.Thread(target=self._work, args=(job,)).start()

    def _work(self, job: WebhookJob) -> None:
        with self.work_lock:
            work(job, self.transactions)

    def keep(self, kept: KeptDelivery) -> None:
        print("kept a delivery the SDK could not read", kept.reason)


def main() -> None:
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("", port), webhook_endpoint(DemoStores({})))
    print("Listening on http://localhost:%d%s<subaccountId>" % (port, DELIVERY_PREFIX))
    server.serve_forever()


if __name__ == "__main__":
    main()
