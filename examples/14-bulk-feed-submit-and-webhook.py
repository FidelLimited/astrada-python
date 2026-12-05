"""Recipe 14: submit a network bulk feed, hear when its state changes, and read its results.

With bulk enrollment the card network sends Astrada a company's cards on a schedule. You
register the company's program as a network bulk feed on a subaccount; the feed starts
`submitted`, and Astrada sends `networkbulkfeed.statechanged` when it moves on: `active` once
cards arrive, `failed` (Visa only) with an `errorReason`, or later `deactivated`. This:
- submits the feed, and on a 409 (the feed exists already) finds the existing one and uses it,
  so submitting again is safe. The SDK sends an Idempotency-Key with the create and retries it
  under that key, so do not wrap it in a retry loop of your own. A 409 with code
  IDEMPOTENCY_KEY_IN_FLIGHT is not a duplicate feed: the first attempt may still be running, so
  it is raised for you to try again later;
- handles `networkbulkfeed.statechanged` as a step of recipe 1's worker: recipe 1 receives,
  checks and queues the delivery, then this reads the feed again and its cards. Add
  `networkbulkfeed.statechanged` to the event types of recipe 2's webhook;
- reads the results: the feed's state now (the event says what changed; a later event may
  have moved it on) and its card subscriptions counted by state.

In the sandbox, play the network with the bulk feed simulation: see "Test bulk enrollment in
the sandbox" and the sandbox test recipes page. This recipe uses only calls that also work in
production.

Scopes: network-bulk-feeds:write (submit), network-bulk-feeds:read, card-subscriptions:read.
Environment: sandbox or production.

Run it:  python examples/14-bulk-feed-submit-and-webhook.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET, ASTRADA_ENVIRONMENT
         (sandbox or production, default sandbox), ASTRADA_SUBACCOUNT_ID, FEED_NETWORK (VISA,
         MASTERCARD or AMEX) and FEED_NETWORK_REFERENCE (the company's reference at that
         network: a Visa RPIC such as 1_123_45_6789, a Mastercard Delivery ID such as
         G1234567, an Amex Recipient ID such as R123456).
"""

import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Mapping, Optional, Tuple

import astrada


# cookbook:start submit
def submit_bulk_feed(client: astrada.Astrada, params: Mapping[str, Any]) -> Tuple[astrada.NetworkBulkFeeds, bool]:
    """Creates the feed, or finds the one that exists already (409). Returns (feed, created)."""
    try:
        return client.network_bulk_feeds.create(params), True
    except astrada.IdempotencyKeyInFlightError:
        raise  # still running after the SDK's retries: not a duplicate feed. Try again later.
    except astrada.ConflictError:
        # 409: a feed for this network reference exists. Use it when it is on this subaccount.
        for feed in client.network_bulk_feeds.list_all(network_reference=params["networkReference"],
                                                        subaccount_id=params["subaccountId"]):
            if feed.network == params["network"]:
                return feed, False
        raise  # it exists, but not on this subaccount: a person needs to look
# cookbook:end submit


# cookbook:start feed-results
@dataclass
class FeedResults:
    """What a feed has done so far."""

    feed_id: str
    state: str
    type: Optional[str]
    # Why it failed, when `state` is `failed` (Visa only).
    error_reason: Optional[str]
    # The card subscriptions the feed made, counted by their state.
    subscriptions_by_state: Dict[str, int] = field(default_factory=dict)


# cookbook:end feed-results
# cookbook:start results
def read_feed_results(client: astrada.Astrada, feed_id: str) -> FeedResults:
    """Reads the feed as it is now, and counts its card subscriptions by state."""
    feed = client.network_bulk_feeds.get(feed_id)
    results = FeedResults(str(feed.id), feed.state, feed.type, feed.error_reason)
    for subscription in client.card_subscriptions.list_all(network_bulk_feed_id=feed_id, limit=100):
        results.subscriptions_by_state[subscription.state] = results.subscriptions_by_state.get(subscription.state, 0) + 1
    return results
# cookbook:end results


# cookbook:start on-event
def on_bulk_feed_event(
    client: astrada.Astrada,
    job: Any,
    report: Callable[[FeedResults, Dict[str, str]], None],
) -> Optional[FeedResults]:
    """The worker step for `networkbulkfeed.statechanged`: call it from recipe 1's `work` with
    its job (`job.event` is the verified event). Returns the feed's results, or None for another
    event type. Safe to repeat."""
    event: astrada.WebhookEvent[Any] = job.event
    if event.type != "networkbulkfeed.statechanged" or not isinstance(event.raw, dict):
        return None
    feed_id = event.raw.get("id")
    if not isinstance(feed_id, str):
        return None
    results = read_feed_results(client, feed_id)
    report(results, {"old_state": str(event.raw.get("oldState")), "new_state": str(event.raw.get("newState"))})
    return results
# cookbook:end on-event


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
    network = require_env("FEED_NETWORK")
    if network not in ("VISA", "MASTERCARD", "AMEX"):
        raise SystemExit("FEED_NETWORK must be VISA, MASTERCARD or AMEX")
    with client_from_env() as client:
        feed, created = submit_bulk_feed(client, {
            "network": network,
            "networkReference": require_env("FEED_NETWORK_REFERENCE"),
            "subaccountId": require_env("ASTRADA_SUBACCOUNT_ID"),
        })
        print("submitted" if created else "already there", feed.id, feed.state)
        # The state changes later; recipe 1 receives the event and on_bulk_feed_event reads the results.
        print(read_feed_results(client, str(feed.id)))


if __name__ == "__main__":
    main()
