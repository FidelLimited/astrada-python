# Astrada Python SDK

The Python client for the [Astrada API](https://docs.astrada.co): subaccounts, enrollment links,
card subscriptions, transactions, webhooks, the Banking API and the sandbox simulations, from one
client object.

The SDKs have no card-enrollment methods. Card enrollment happens in the browser with the Unified
Enrollment SDK v2 or an enrollment link. If you are an approved direct-API partner and send card
data through the generic request method, it passes through your server and your PCI scope applies.

Python 3.10+ (every Python version its maintainers still support is tested; one is dropped only
in a major release). API version 2024-02-28.

The SDK is sync only: there is no async client. In async code, run calls in a worker thread
(`await asyncio.to_thread(client.subaccounts.get, subaccount_id)`); one client can be shared
between threads.

**Start here:** [sign up for a sandbox](https://astrada.co/sandbox) ·
[Getting Started](https://docs.astrada.co/docs/getting-started-1) ·
[Authentication](https://docs.astrada.co/docs/authentication) ·
[API reference](https://docs.astrada.co/reference)

Questions: support@astrada.co. Bugs and feature requests: [GitHub issues](https://github.com/FidelLimited/astrada-python/issues).
Security problems: report them privately as [SECURITY.md](https://github.com/FidelLimited/astrada-python/blob/main/SECURITY.md) explains.

## Install

```sh
pip install astrada
```

## First call

With the sandbox credentials from your sign-up in `ASTRADA_ACCOUNT_ID`, `ASTRADA_CLIENT_ID` and
`ASTRADA_CLIENT_SECRET`, list your subaccounts:

```python
import astrada

client = astrada.Astrada(environment="sandbox")  # reads the three variables
for subaccount in client.subaccounts.list(limit=5).items:
    print(subaccount.name)
```

## Log in

Sandbox credentials are shown when you sign up at [astrada.co/sandbox](https://astrada.co/sandbox);
Astrada gives you production credentials during onboarding (see
[Authentication](https://docs.astrada.co/docs/authentication)). Sandbox and production are separate
environments with separate credentials, so the client asks which one you mean.

```python
import os

import astrada

client = astrada.Astrada(
    account_id=os.environ["ASTRADA_ACCOUNT_ID"],
    client_id=os.environ["ASTRADA_CLIENT_ID"],
    client_secret=os.environ["ASTRADA_CLIENT_SECRET"],
    environment="sandbox",  # or "production"
)
```

The client logs in on its first call, keeps the token and gets a new one shortly before it expires.
The card APIs and the Banking API share that one login. If you leave out the three credentials, the
client reads the `ASTRADA_ACCOUNT_ID`, `ASTRADA_CLIENT_ID` and `ASTRADA_CLIENT_SECRET` environment
variables.

What a failed login raises:

| Login answer | Raises |
|---|---|
| `400` or `401` (refused) | `astrada.AuthenticationError`, with the reason the login service gave and a hint; nothing is sent to the API |
| `404` (a wrong `account_id`) | `NotFoundError` |
| `429` (rate limited) | `RateLimitError`, after the login is retried like other calls |
| `5xx` (failed on Astrada's side) | `ServerError`, after the login is retried like other calls |

A refused login's message reads, for example:

```text
Login failed (401): Invalid client or Invalid client credentials. Check client_id and client_secret, and that they were made in this environment (sandbox and production credentials are separate).
```

`e.detail` is the login service's own `error_description` (None when it sent only an error code,
which is in `e.code`).

If the API answers `401` to a call (the token was revoked or ended early), the client forgets the
token, logs in again and sends that call once more. A second `401` raises
`astrada.UnauthorizedError`; the client does not keep trying.

## Mint a token for the browser enrollment SDK

The Unified Enrollment SDK v2 in your page asks your backend for a token (its `getAccessToken`
option). Mint it with your **SDK client**: the separate client id and secret Astrada gives you for
the browser.

Never hand the browser a token of your backend client: it would carry every scope the backend
holds, writes and `banking:admin` included. So `mint_sdk_access_token` refuses the backend client's
own `client_id` unless that client calls the sandbox API.

**Scopes.** The token carries every scope the SDK client holds; the login does not narrow a token on
request. List in `allowed_scopes` only the scopes the browser calls need, from the [SDK credentials
table](https://docs.astrada.co/docs/authentication#sdk-credentials):

- the ones in the sample. `card-subscriptions:create` enrolls cards and cannot deactivate one; a new
  SDK client holds it. `card-subscriptions:write` can also deactivate cards: take it off the list
  once Astrada has switched your SDK client and cards enroll with the new token;
- `cards:read` if you want the card lookup;
- `network-bulk-feeds:write` if your SDK client holds it in place of
  `network-bulk-enrollments:write`, for bulk enrollment requests on admin pages.

Never list `banking:admin` or `webhooks:write`. If your SDK client holds any scope the browser does
not need, ask Astrada to remove it. If you do not offer bank sign-in, leave out the two banking
scopes and have them removed too.

With `allowed_scopes`, the call raises `UnexpectedScopesError` instead of returning a token that
carries any scope outside the list (the check covers the scopes the login states in its answer). A
token missing a listed scope is still returned.

**What a token reaches.** The token is not tied to one subaccount. Until it expires it works on
every subaccount of your account:

- for card enrollment and card lookups;
- with the banking scopes, for bank links and bank data;
- with the bulk enrollment scopes, for bulk enrollment requests.

Your server decides who gets a token, not what the token reaches. So check that the signed-in user
may use the subaccount the page opens, and remember that a user who copies the token can call the
API with it until it expires.

Sandbox self sign-up only, never in production: that account has one client for both uses, so its token carries
every backend scope. There, leave `allowed_scopes` out (the default, None).

```python
import os

token = client.mint_sdk_access_token(
    os.environ["ASTRADA_SDK_CLIENT_ID"],
    os.environ["ASTRADA_SDK_CLIENT_SECRET"],
    allowed_scopes=["subaccounts:read", "card-subscriptions:read", "card-subscriptions:create",
                    "card-subscriptions:write",  # only until Astrada has switched your SDK client to :create
                    "card-verifications:read", "card-verifications:write", "enrollment-methods:write",
                    "network-bulk-enrollments:write", "banking:read", "banking:write"],  # Example: replace with the scopes the browser calls need
)  # return this from your backend's token route, as plain text
```

## List subaccounts

```python
page = client.subaccounts.list(limit=2)
for subaccount in page.items:
    print(subaccount.id, subaccount.name)
```

Every API area is a namespace of the client (`client.subaccounts`, `client.enrollment_links`,
`client.card_subscriptions`, `client.transactions`, `client.webhooks`, `client.bank_links` and so
on; the full list is under [Reference](#reference)). Each method returns a model with typed
attributes. Ids can be given as `str` or `uuid.UUID`.

A model's `to_dict()` gives a dictionary with the API's field names that keeps Python values: ids
are `UUID`, times are `datetime` and dates are `date`, so `json.dumps` cannot write it.

To store or send a model as JSON, use `to_json_dict()`, which gives the same dictionary with those
values as the strings the API sends, or `to_json()` for the JSON text. A field the API sent as
`null` is written as `null`, and a field it left out stays out.

```python
import json

subaccount = client.subaccounts.get("2f8a3c1e-5b6d-4e7f-8a9b-0c1d2e3f4a5b")
print(json.dumps(subaccount.to_json_dict()))
```

To read every page, see [Pagination](#pagination).

## Enroll a card

An enrollment link is a hosted page where a cardholder enrolls their card. Create one for a
subaccount and send its `url` to the cardholder. A request body is the model or a dict with the
field names of the API reference:

```python
subaccount_id = page.items[0].id

link = client.enrollment_links.create({
    "subaccountId": str(subaccount_id),
    "kind": "cardholder",  # a personal link; "team" makes one link for many people
})
print("Send this link:", link.url)
```

When the cardholder finishes, a card subscription exists for their card (and a
`cardsubscription.created` webhook is sent, see [Webhooks](#receive-webhooks)):

```python
subscriptions = client.card_subscriptions.list(subaccount_id=subaccount_id)
for subscription in subscriptions.items:
    print(subscription.card_id, subscription.state)
```

Other ways to enroll (the embedded enrollment SDK, network bulk feeds and bank linking) are
described in the [enrollment guides](https://docs.astrada.co/docs).

## Find out why a card failed

A card whose verification failed has a failed verification with a `failure_reason`: a stable
`category` to branch on, a `description` you can show the cardholder, and whether a retry can
work (`retryable`).

```python
card_id = subscriptions.items[0].card_id

for verification in client.card_verifications.list(
    card_id=card_id, state=astrada.CardVerificationState.FAILED
).items:
    reason = verification.failure_reason
    if reason is not None:
        print(reason.category, reason.description, "retryable:", reason.retryable)
```

## Simulate activity in the sandbox

The sandbox can make test transactions on enrolled cards and simulate network bulk files (see
[Sandbox API](https://docs.astrada.co/docs/sandbox-api)). Those methods are on `client.sandbox`.
The simulation's `amount` is in minor units (4500 is 45.00), while every amount the API returns,
such as `transaction_hold_amount`, is in major units (`45.0`).

```python
from astrada.sandbox import SimulateTransactionRequest

accepted = client.sandbox.simulate_transaction(
    SimulateTransactionRequest(
        card_id=card_id, type=astrada.SimulationTransactionType.AUTHORIZATION, amount=4500
    )
)
print(accepted)
```

The simulation runs in the background; the transaction then shows up in
`client.transactions.list()` and in your webhooks.

To convert between the two, `astrada.to_minor_units(amount, currency)` and
`astrada.from_minor_units(minor, currency)` use each currency's minor unit (JPY has none, KWD has
three). Both are exact: `to_minor_units` reads a float as written (`12.34` is 1234 cents) and
rounds half away from zero, and `from_minor_units` returns a `Decimal`. To add up amounts, add
their minor units, never the floats.

```python
total_minor = astrada.to_minor_units(12.34, "USD") + astrada.to_minor_units(0.66, "USD")  # 1300
print(astrada.from_minor_units(total_minor, "USD"))  # 13
print(astrada.to_minor_units(1500, "JPY"))  # 1500
```

`client.sandbox` only works on a sandbox client: on a client made with
`environment="production"` (or with a `base_url` that is not the sandbox API), every
`client.sandbox` method raises `astrada.SandboxOnlyError` before sending anything, not even the
login. To send sandbox calls through a proxy or a local mock, mark it:
`astrada.Astrada(environment="sandbox", base_url="http://localhost:4010", sandbox_base_url=True)`.

## Clear test data in the sandbox

`client.sandbox` also has the sandbox-only deletes, for clearing test data between runs. They
cannot be undone.

- `delete_subaccount`: the subaccount and everything under it (bank links, card subscriptions,
  cards, transactions, bulk feeds and webhooks).
- `delete_card_subscription`.
- `delete_network_bulk_feed`.

Each returns when the delete has finished, or raises `ServerError` (`502`) when a step failed.
Calling it again after a failure is safe, because finished steps are skipped. The SDK never retries
them itself, since a second call while the first is still running is not safe.

**A delete that outlasts the gateway.** The sandbox API's gateway answers `504` after 29 seconds
while a longer delete keeps running (the SDK's own 5-minute wait cannot extend that). After a
`504`:

1. Read the resource (`client.subaccounts.get`, `client.card_subscriptions.get`,
   `client.network_bulk_feeds.get`) every few seconds.
2. `404` (`NotFoundError`) means the delete finished.
3. A delete runs for at most about 5 minutes, so if the resource still answers after 6 minutes, the
   first delete has stopped part-way and calling it again is safe (finished steps are skipped).

A `401` raises `UnauthorizedError` without sending the delete again; the client forgets the refused
token, so the next call logs in again. Production has no delete calls, and these raise
`astrada.SandboxOnlyError` outside the sandbox.

```python
client.sandbox.delete_subaccount(subaccount_id)
```

## Test bulk enrollment in the sandbox

Bulk enrollment enrolls a company's cards from the card network's bulk feed. In the sandbox you
create the feed as in production, then make the network "deliver" a feed file with
`client.sandbox.simulate_bulk_feed_file`. Its `type` is:

- `"vcf"` or `"vbds"` (Visa);
- `"smartdata"` (Mastercard);
- `"gl"` (American Express).

The simulated cards come from a fixed sandbox test-card pool, and each one becomes a card
subscription on the feed (see
[Testing Bulk Enrollment](https://docs.astrada.co/docs/sandbox-bulk-enrollment)).

```python
feed = client.network_bulk_feeds.create({
    "network": astrada.NetworkCode.VISA, "networkReference": "1_123_45_6789",
    "subaccountId": str(subaccount_id),
})

client.sandbox.simulate_bulk_feed_file(
    type="vcf", network_reference="1_123_45_6789", card_count=3, transactions_per_card=1
)

bulk_cards = client.card_subscriptions.list(network_bulk_feed_id=feed.id)
print(len(bulk_cards.items), "card(s) on the feed so far")
```

The file is processed in the background, so the cards appear a short while after the call. Each
of the four file kinds also has its own method (`simulate_bulk_feed_file_vcf` and so on), and the
same sandbox-only check applies to all of them. A Visa feed's `type` is `None` until its first
file arrives.

## Receive webhooks

`astrada.WebhookHandler` checks each delivery's signature with the webhook's `secret` (returned
once when you create the webhook) and calls the handler you registered for its event type. The
handler's `event.data` is typed by the event type:

| Event type | `event.data` |
|---|---|
| `transaction.created`, `transaction.updated` | `Transaction` |
| `transactionmessage.created` | `TransactionMessage` |
| `cardsubscription.*` | `CardSubscription` |
| `cardholder.updated` | `Cardholder` |
| the other events | the parsed JSON (a `dict`) |

**Every event's body as a model.** `event.payload` is the body read as its event type's model from
the API definition, for every event type, including those whose `data` is a `dict` (`data` stays as
the table above says, so code that indexes it keeps working):

| Event type | `event.payload` |
|---|---|
| `transaction.created`, `transaction.updated` | `TransactionWebhookPayload` |
| `transactionmessage.created` | `TransactionMessageWebhookPayload` (no `_links`, as real deliveries send none) |
| `cardsubscription.*` | `CardSubscriptionWebhookPayload` |
| `cardholder.updated` | `CardholderWebhookPayload` |
| `banklink.completed` | `BankLinkCompletedWebhookPayload` |
| `bankaccount.state_changed` | `BankAccountStateChangedWebhookPayload` |
| `banktransaction.created` | `BankTransactionCreatedWebhookPayload` |
| `banktransaction.deleted` | `BankTransactionDeletedWebhookPayload` |
| `transaction.match.created` | `TransactionMatchCreatedWebhookPayload` |
| `transaction.match.deleted` | `TransactionMatchDeletedWebhookPayload` |
| `networkbulkfeed.statechanged` | `NetworkBulkFeedWebhookPayload` |
| `enrichment.merchant.created` | `MerchantEnrichmentWebhookPayload` |

`event.payload_as(astrada.BankLinkCompletedWebhookPayload)` gives it typed, or None when the
payload is not that model. `event.payload` is None for an event type newer than this SDK and for a
body that does not fit its model; that does not make the event unreadable, and its `data` is
unchanged. `astrada.webhooks.EVENT_PAYLOAD_MODELS` holds the same mapping.

**A transaction's messages.** A `transaction.created` or `transaction.updated` delivery carries the
transaction's messages under `_embedded.messages`. `event.messages` gives them as
`astrada.TransactionWebhookMessage` objects, so you need not read `_embedded` yourself:

- it is an empty list when the delivery has no messages, and for every other event type;
- reading it never raises: a message this SDK cannot read is left out of it and listed, as sent, in
  `event.unreadable_messages`, and a body that does not fit the `Transaction` model still gives the
  messages it has (the event is then `unreadable`, as below).

Each is a short form of a transaction message; `client.transactions.messages(event.data)` reads the
full ones (see [A transaction's messages](#a-transactions-messages)).

`"*"` registers a handler for every event type. It also gets a delivery this SDK cannot read
(`event.unreadable` is True and `event.raw` is the parsed body), so it can store deliveries for a
replay. A signed body that is not JSON reaches no handler: `handle` raises `WebhookNotJsonError`,
whose `event.raw` and `event.data` are the body's bytes.

**Where the event type comes from.** The event type comes from the `webhook-event-type` header,
which the signature does not cover (it covers the delivery's id, time and body). The body is read as
the type the header names. A `.created` and an `.updated` of one resource have the same body, so
the header alone tells them apart.

When a body has a top-level `eventType` (which the signature covers, as it is part of the body), the
SDK dispatches on that instead, and a header that says otherwise is refused with
`WebhookEventTypeMismatchError`.

**A body that does not fit its type.** A body that is not the kind of object the header names (a
transaction body sent as `cardholder.updated`, say) is refused with `WebhookEventTypeMismatchError`,
a subclass of `WebhookVerificationError`. Astrada's retry would send the same delivery, so a retry
cannot fix it: keep the raw body, the headers and the error message, then answer `2xx`.

Astrada will not send that event again, so the kept copy is all there is of it (if the SDK's shape
check is behind an API change, it is a real event).

The check asks only for fields a body must have, so a field the API adds later never fails it, with
two exceptions that tell a deleted body from a created one. These are refused:

- a `banktransaction.created` body with a non-null `deletedAt`;
- a `transaction.match.created` body with a top-level `reason` that is not null.

**What to answer:**

| Outcome | What it means | Answer |
|---|---|---|
| `handle` returns | the body was read and the handlers ran (or none is registered for the type) | `2xx`, as soon as handling returns |
| `WebhookVerificationError` | the signature does not match, the delivery's time is more than five minutes before or after your server's clock, or a webhook header is missing | `400` |
| `WebhookEventTypeMismatchError` (a `WebhookVerificationError`) | signed, but the body does not fit its type header (above) | keep a copy, then `2xx` |
| `WebhookNotJsonError` (a `WebhookPayloadError` and a `WebhookVerificationError`; catch it first) | signed, but the body is not JSON | keep a copy, then `2xx` |
| `WebhookPayloadError` | signed, but the body does not fit the event type's model (often an SDK older than the event), and a handler is registered for its type; the `"*"` handlers got it first | store it and answer `500`; `2xx` once stored and failed `MAX_UNREADABLE_DELIVERIES` times |
| `handle` returns with `event.unreadable` True | the same, with no handler registered for its type | as for `WebhookPayloadError` |

`WebhookPayloadError.field` (and `event.unreadable_field`) names the field that did not fit, such as
`transactionOccurrenceDate`.

**Answer promptly.** Keep handlers short (record or queue the event, then return). Answer `2xx` as
soon as handling returns; do slow work afterwards.

<!-- standalone -->
```python
import os

from flask import Flask, request

import astrada

app = Flask(__name__)
webhooks = astrada.WebhookHandler(os.environ["ASTRADA_WEBHOOK_SECRET"])
# After this many unreadable deliveries of one event, answer 2xx and rely on the stored copy.
MAX_UNREADABLE_DELIVERIES = 3


@webhooks.on(astrada.EventType.TRANSACTION_CREATED)
def on_transaction(event: astrada.WebhookEvent[astrada.Transaction]) -> None:
    print("New transaction", event.data.id, event.data.transaction_hold_amount)


def keep_delivery(body: bytes, headers: dict[str, str], problem: str) -> None:
    """Replace with your own store, for a signed delivery a retry cannot fix (a type mismatch, or a
    body that is not JSON). Save the raw body, the headers (lower-case names: webhook-id,
    webhook-timestamp, webhook-event-type) and the error message: after a 2xx Astrada does not
    send this event again, so this copy is all there is of it. Until you replace it, it raises, so
    the handler answers 500 and the delivery is not lost."""
    delivery = headers.get("webhook-id")
    raise NotImplementedError("keep_delivery is not set up (delivery %s)" % delivery)


def keep_and_answer(body: bytes, headers: dict[str, str], error: Exception) -> tuple[str, int]:
    """Keep a delivery a retry cannot fix, then answer 2xx; 500 if it could not be kept."""
    delivery = headers.get("webhook-id")
    try:
        keep_delivery(body, headers, str(error))
    except Exception as failure:
        print("Webhook not kept", delivery, type(failure).__name__)
        return "", 500  # not kept: Astrada must deliver it again
    print("Webhook kept", delivery, error)
    return "", 204


def store_unreadable(event: astrada.WebhookEvent[object], body: bytes) -> int:
    """Replace with your own store (a table keyed by event.id). Save event.id, event.type,
    event.timestamp, the raw body, the time of the check, event.unreadable and
    event.unreadable_messages (so a replay of a partial delivery knows which messages were
    missing), and return how many times this id has been saved, counting this one. Until you
    replace it, it raises, so the handler answers 500 and Astrada delivers the event again."""
    raise NotImplementedError("store_unreadable is not set up (delivery %s)" % event.id)


@app.post("/astrada/webhooks")
def astrada_webhook() -> tuple[str, int]:
    body = request.get_data()
    # Lower-case names, so a store can read headers["webhook-id"] (Flask gives "Webhook-Id").
    headers = {name.lower(): value for name, value in request.headers.items()}
    try:
        event = webhooks.handle(body, headers)
    except astrada.WebhookEventTypeMismatchError as mismatch:
        # Signed, but the body and its webhook-event-type header disagree, and a retry would send
        # the same delivery. Keep a copy, then answer 2xx: Astrada does not send this event again.
        return keep_and_answer(body, headers, mismatch)
    except astrada.WebhookNotJsonError as not_json:
        # Signed, but not JSON: a retry would send the same bytes. Keep it, then answer 2xx.
        return keep_and_answer(body, headers, not_json)
    except astrada.WebhookVerificationError:
        return "", 400  # a bad signature, too old or missing headers: refuse it
    except astrada.WebhookPayloadError as error:
        print("Unreadable webhook", error.event.id, "at", error.field)
        event = error.event
    if event.unreadable or event.unreadable_messages:
        # Signed by Astrada (the check passed), but this SDK cannot read the body, or one of a
        # transaction's messages (event.messages has the others). Store it first; answer 2xx only
        # once it is stored.
        try:
            failures = store_unreadable(event, body)
        except Exception as error:
            # The type only: an error from a database driver can include the body it was given.
            print("Unreadable webhook not stored", event.id, type(error).__name__)
            return "", 500  # not stored: Astrada must deliver it again
        print("Unreadable webhook stored", event.id, failures, len(event.unreadable_messages))
        if event.unreadable:
            return "", 204 if failures >= MAX_UNREADABLE_DELIVERIES else 500
    # Record event.id as handled in your store here, so a replay or a repeated delivery can skip it.
    # Answer 2xx as soon as handling returns; do slow work afterwards.
    return "", 204
```

**`400` only for a bad delivery.** Answer `400` only for a `WebhookVerificationError` other than
`WebhookEventTypeMismatchError`: a bad signature, a stale timestamp or a missing webhook header. A
type mismatch, and a signed body that is not JSON, are kept and answered `2xx`, and are not sent
again.

**An unreadable delivery** is signed but this SDK cannot read it: store it, then answer `500` so
Astrada delivers it again. Answer `2xx` once it is stored and has failed
`MAX_UNREADABLE_DELIVERIES` times (3 here; choose your own).

With only `event.unreadable_messages`, the transaction itself was read and handled, so the sample
stores the delivery and answers `204`; replay only its missing messages later.

**Recovering a stored event.** The stored copy is how you recover the event: after updating the
SDK, read each stored delivery with `astrada.parse_stored_webhook(body, event_type, id, timestamp)`.
It checks no signature (the five-minute limit would refuse a stored delivery anyway). So:

- give it only deliveries you stored after the check passed, and keep the time of that check with
  them;
- store whether a delivery was partial, so a replay knows which part is missing.

**Replay with care:**

- Skip a stored delivery whose id you already handled (except a partial delivery, whose transaction
  you handled but whose missing messages you have not), because a retry can succeed once the SDK
  is updated.
- The stored body is a snapshot: for a transaction, apply it only if its `data.updated_at` is newer
  than your copy's; for other resources, fetch the current state first. (`event.timestamp` is when
  the delivery was sent, so a late retry carries a newer one; do not compare it.)
- Mark the stored row as handled, or delete it, once it is done.

Deliveries can repeat: `event.id` is the same on every retry of one event.
`astrada.verify_webhook(body, headers, secret)` does the check alone and returns the
`WebhookEvent`, if you dispatch events yourself.

## Test your webhook handler

`astrada.sign_test_webhook(secret, body)` returns the headers a real delivery of `body` would carry,
signed with `secret`, so your tests can post a sample event to your own endpoint with the
signature check on. Send the body exactly as signed. The [Event Types
reference](https://docs.astrada.co/reference/event-types) has a sample body for each event type.

```python
import json

test_secret = "whsec_" + "dGVzdCBzZWNyZXQgb2YgdGhpcnR5LXR3byBieXRlcyE="  # any whsec_ value
sample = json.dumps({"bankLinkId": "enrollment_792dcb7d", "bankAccounts": []})
headers = astrada.sign_test_webhook(test_secret, sample, event_type="banklink.completed")

test_handler = astrada.WebhookHandler(test_secret)
received = test_handler.handle(sample, headers)  # in your tests, post to your endpoint instead
print(received.type, received.data)
link = received.payload_as(astrada.BankLinkCompletedWebhookPayload)
if link is not None:
    print(link.bank_link_id, len(link.bank_accounts))
```

## A transaction's messages

A transaction lists its messages (the authorization, then the clearing, a reversal or a refund) as
links in `_links.messages`. `client.transactions.messages(transaction)` reads each one, one call
at a time (which stays clear of rate limits), and returns them oldest first by
`created_date_time`, when Astrada recorded them:

- a message whose `created_date_time` cannot be read goes last, and messages with the same time
  keep their link order;
- an error from one of the reads (`NotFoundError`, `RateLimitError` and the rest) is raised as it
  is;
- a link with no readable id is skipped without an error and makes no call, so the result can
  hold fewer messages than `_links.messages` has links;
- it needs the `transaction-messages:read` scope.

`astrada.message_ids(transaction)` gives the ids alone, in link order, with no call to the API. It
reads each id from the end of the link's path (a full URL or a bare path; a trailing slash is
ignored and the id is percent-decoded), and leaves out a link with no id.

```python
def print_messages(transaction: astrada.Transaction) -> None:
    print(transaction.id, "has messages", astrada.message_ids(transaction))
    for message in client.transactions.messages(transaction):
        print(message.message_type, message.result, message.created_date_time.isoformat())
```

## Reading transaction times

A transaction message's `date_time` is a `datetime`, and what it holds depends on the card network:

- Visa and Amex send UTC (a `Z` in the API): `date_time` is timezone-aware, an exact moment.
- Mastercard sends the merchant's local date and time with no offset: `date_time` is naive. It is the
  wall-clock time where the card was used, and Astrada does not receive that merchant's time zone, so it is
  not an exact moment. Do not call `.timestamp()` or `.astimezone()` on it (Python would use your server's
  zone), and do not compare or sort it with an aware value (`TypeError`).
- Some messages carry an end-of-day value rather than the moment they happened:
  - Visa clearings (`FINL_ADVC`): the settlement date at `23:59:59Z`;
  - Visa refunds: `23:59:59Z` on the day Astrada received them;
  - Mastercard clearings: the settlement date at `23:59:59` with no offset;
  - Amex clearings: the business date at `23:59:59Z`.

  Visa reversals keep the time they happened. Use the transaction's `transaction_occurrence_date`
  for the purchase date.
- For other networks (such as `OPEN_BANKING`) the definition does not say which zone applies: an aware
  value is exact, a naive one is a wall time of unknown zone.

To order messages across networks, use `created_date_time`: when Astrada recorded the message, in UTC.
A `transaction.created` or `transaction.updated` webhook carries a short form of each message in
`_embedded.messages`; the event gives them as `event.messages`, with `date_time` read the same way.

```python
message = client.transaction_messages.get("3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b")
if message.date_time.tzinfo is None:
    print("local time, no zone (the merchant's for Mastercard):", message.date_time.isoformat())
else:
    print("UTC:", message.date_time.isoformat())
print("recorded:", message.created_date_time.isoformat())
```

## Filter, sort and expand lists

List methods take their filters as keyword arguments next to `limit`. Several filters return only
what matches all of them, with one exception: `client.transactions.list` answers `400` to `card_id`
and `network_bulk_feed_id` together.

`client.transactions.list` also has:

- `company_id`, `legal_entity_id` and `legal_entity_name` filters, which read cardholder data, so
  they need the `cardholder:read` scope;
- `order`: `"desc"` (newest `created_at` first) is the default; `"asc"` is oldest first.

**Expand.** `expand` inlines related resources in the same response, so a transaction can carry
its card, card subscription and cardholder without more calls. `astrada.expanded(resource)` gives
them as typed fields, so you need not read `embedded` yourself:

| Resource | `astrada.expanded(resource)` fields |
|---|---|
| `Transaction` | `card`, `card_subscription`, `cardholder` |
| `CardSubscription` | `card`, `cardholder` |
| `Card` | `cardholder` |

A field is None when you did not ask for it, or when the resource no longer exists (the card of a
card subscription that was deleted, a card with no cardholder data). Each expanded resource needs
its own read scope (`cards:read`, `card-subscriptions:read`, `cardholder:read`).

An expanded resource shows its current values, except a cardholder's `corporate`, which is the one
in effect on the transaction's date (its `network_token` is always the current one).

```python
some_subaccount = "6f1c2a3b-4d5e-4f60-8a7b-9c0d1e2f3a4b"

# Filters: the subaccount's active card subscriptions, and its US cards that expire in 2027.
active = client.card_subscriptions.list(
    subaccount_id=some_subaccount, state=astrada.CardSubscriptionState.ACTIVE, limit=50
)
expiring = client.cards.list(subaccount_id=some_subaccount, country="USA", expiry_year=2027)
print(len(active.items), len(expiring.items))

# Sort and expand: the oldest transactions first, each with its card and cardholder inlined.
transactions = client.transactions.list(
    subaccount_id=some_subaccount,
    order=astrada.SortOrder.ASC,
    expand=[astrada.TransactionExpand.CARD, astrada.TransactionExpand.CARDHOLDER],
    limit=10,
)
for transaction in transactions.items:
    inlined = astrada.expanded(transaction)  # each field None when it was not inlined
    card, cardholder = inlined.card, inlined.cardholder
    print(transaction.id, card.last4digits if card else None, cardholder.last_name if cardholder else None)
```

`list_all` (see [Pagination](#pagination)) keeps the filters, the order and `expand` on every page.

The eight `*ListEmbedded` classes (`CardListEmbedded` and the rest) are no longer in
`astrada.__all__`: the list methods unwrap them, so `from astrada import *` leaves them out. Code
that imports one by name (`from astrada import CardListEmbedded`) keeps working.

## Enums

Every set of values the API defines has a class in `astrada` with one member per value:
`EventType`, `MessageType`, `TransactionStatus`, `CardSubscriptionState`, `SortOrder`, `Network`
(lower case, as on `card.network`), `NetworkCode` (upper case, as bulk feeds and sandbox
simulations take it), and the Banking API's and the sandbox's own.

A member is a `str` holding the value, so it goes wherever a string is expected (a body, a filter)
and compares equal to the plain string a response holds. Model fields stay strings: a value added
to the API after your SDK version is kept as the string the API sent, so keep an `else` branch.

```python
for transaction in transactions.items:
    if transaction.status == astrada.TransactionStatus.SETTLED:
        print("settled", transaction.id)
    elif transaction.status == astrada.TransactionStatus.PENDING:
        print("on hold", transaction.id)
    else:
        print("status", transaction.status)  # a value newer than this SDK stays a string

print(f"{astrada.MessageType.AUTH_REQU}")  # a member prints its value: AUTH_REQU
```

## Pagination

Every list returns one `astrada.Page`:

- `items`;
- `has_more`;
- `next_cursor`, which you pass back as `cursor=` for the next page (for the lists that page by
  offset, such as `client.cards.list`, it is that offset, as a string);
- `raw`: the API's own list object (with `total_items` where the API sends it).

`list_all` reads every page for you and yields the items, asking for the next page only when the
loop gets there:

```python
first = client.subaccounts.list(limit=100)
if first.has_more:
    second = client.subaccounts.list(limit=100, cursor=first.next_cursor)

for each_subaccount in client.subaccounts.list_all(limit=100):
    print(each_subaccount.id)

for bank_link in client.bank_links.list_all():
    print(bank_link.id, bank_link.state)
```

`astrada.paginate(list_method, ...)` from 2.x still works with the generated methods
(`astrada.paginate(client.subaccounts.api.list_subaccounts, limit=100)`), typed by the list it reads;
`astrada.pagination.pages` yields whole pages instead.

## Errors

Every error a call raises is a subclass of `astrada.AstradaError`, and so are the webhook errors
(`WebhookVerificationError`, `WebhookPayloadError`). That includes a call that got no answer: a
network failure, a timeout or a body cut off on the way raises `AstradaConnectionError` (or its
subclass `AstradaTimeoutError`) in place of urllib3's own exception.

An error answer from the API (a subclass of `astrada.ApiException`) has:

- `status`, `title` and `detail`;
- `code`, when the API sends one;
- `items`: the problems listed in a `400` or `422`;
- `raw`: the error body, parsed, and `body`: the raw text;
- `retry_after_seconds`, `request_id`, `correlation_id` and `headers`.

The names are the same in the TypeScript and Java SDKs (Java ends them in `Exception`).

These are not `AstradaError`s; they mean a mistake in your code or setup, not a failed call:

- `ValueError` when the client is made with a wrong setting (`astrada.Astrada(environment="staging")`,
  or no credentials passed or in the environment), from `client.sandbox.simulate_bulk_feed_file`
  with an unknown `type`, from `astrada.parse_stored_webhook` for a stored delivery it cannot read,
  and from `MockAstrada.respond` for an operation name that does not exist.
- pydantic's `ValidationError` (a `ValueError`) when you build a model yourself with a wrong value
  (`astrada.SubaccountUpdateParams(name=5)`, or `from_dict`); a dict passed to a method instead
  raises `ApiValueError`.
- `TypeError` for a call Python itself refuses, such as a filter passed positionally.
- An exception raised in your own webhook handler, which `handle` lets through unchanged.

```python
try:
    client.subaccounts.get("00000000-0000-0000-0000-000000000000")
except astrada.NotFoundError as e:
    print("Not found:", e.detail)
except astrada.AstradaError as e:
    print("Failed:", e.status, e.title, e.detail)
```

| Exception | When |
|---|---|
| `AuthenticationError` | The login was refused with `400` or `401` (`detail` is the login service's `error_description`, None when it sent none); its subclass `UnauthorizedError` is a `401` from the API |
| `BadRequestError` | `400`: `items` lists each problem |
| `ForbiddenError` | `403`: often a scope your API client does not have |
| `NotFoundError` | `404` |
| `ConflictError` | `409` |
| `UnprocessableEntityError` | `422` |
| `RateLimitError` | `429` after the retries; `retry_after_seconds` is the wait the API asked for |
| `ServerError` | `5xx` after the retries |
| `AstradaConnectionError` | No answer, or not all of it: the host could not be reached, TLS failed, or the body stopped arriving or was cut off (`status` is 0) |
| `AstradaTimeoutError` | The subclass of `AstradaConnectionError` for a call or a login that timed out (catch it before `AstradaConnectionError`) |
| `ScopeRequiredError` | `403` on a Banking API method that needs a scope, most likely one your API client does not have; `required_scope` names it |
| `SandboxOnlyError` | A `client.sandbox` method, or a sandbox-only path given to `client.request`, on a client that is not set up for the sandbox (nothing was sent) |
| `ApiValueError` | A value refused before sending: a required parameter, body or body field that is missing or empty, or an id that is not a UUID (the message names it, such as `params.subaccountId`) |
| `UnexpectedScopesError` | `mint_sdk_access_token` with `allowed_scopes`: the token carries other scopes (`extra_scopes`), or the login stated none; the token is not returned |
| `ResponseValidationError` | A `2xx` answer whose body this SDK version cannot read into its models (a field of another type, an id that is not a UUID); `field` is the path of the field that failed (such as `_links.self`), `problem` says why, and `body` is the raw response |

**Values and fields this SDK does not know.** A response with a value this SDK version does not
know yet (a new state or event type, say) does not fail: the value is kept as the string the API
sent.

A field this SDK version does not know is kept too, in the model's `additional_properties` (and
`to_dict()` includes it). The exception is the few objects the API definition closes to new fields
(a subaccount's `configurations` and the `WebhookList` page itself), which drop it. A response is
never refused for an unknown field.

**Missing required fields.** A field the API definition requires but a response leaves out is read
as `None`, the same as in the TypeScript and Java SDKs, and stays out when the model is written
back. Its type hint still says it cannot be `None` (see [Type checking](#type-checking)).

To be told instead, make the client with `strict=True` (and
`astrada.WebhookHandler(secret, strict=True)` for webhooks). The call then raises
`ResponseValidationError` (`WebhookPayloadError` for a webhook) whose `field` names the missing
field's path, such as `_links.self.href`.

**Empty date-times.** A date or date-time the API sends as `""` (a Mastercard clearing can carry
one when it has no date) is read as `None` and never raises. With `strict=True`, a required one
sent as `""` is reported the same way as a missing field, naming its path, such as `dateTime`.

```python
later_link = astrada.Link.from_dict({"href": "/cards/1", "expiresAt": "a field from a later API version"})
assert later_link is not None
print(later_link.additional_properties["expiresAt"])
```

## Contacting support

When you ask Astrada support about a failed call, quote its request id: `e.request_id` on the
error, which the error's message also ends with (`Request id: <request id> (correlation id <id>)`).
An error raised before anything was sent (`ApiValueError`, `SandboxOnlyError`) has neither.

Every call sends an `x-correlation-id` header, a new UUID per call that stays the same on its
retries. Pass your own with `correlation_id=` on any method (for example your own request's id) to
find the call in Astrada's logs from your side too. `e.correlation_id` is the one that was sent.

## Retries and timeouts

Each request waits up to 60 seconds. The default retry rules:

| Request | Retried? |
|---|---|
| A `GET`, `HEAD`, `PUT`, `DELETE` or `OPTIONS` that gets a `408`, `429`, `500`, `502`, `503` or `504`, or times out waiting for the answer | twice |
| Any request that could not connect (so nothing reached the API) | yes, except the sandbox deletes |
| Any request after a `401`, except the sandbox deletes and a client made with your own `access_token` | once: the client logs in again and sends it again (see [Log in](#log-in)) |
| A `POST` or `PATCH` that reached the API, whether it got an answer or timed out waiting for one | no: it is never sent again, except the creates listed under [Idempotency keys](#idempotency-keys), which are retried like a `GET`, under the same key |
| The sandbox deletes (see [Clear test data in the sandbox](#clear-test-data-in-the-sandbox)) | no |
| A request whose body stops arriving, or whose connection drops mid-body | no; it raises `AstradaConnectionError` |
| The login | the same way, after a `429`, a `5xx` or a timeout |

- **Waits** between retries: none before the first, then 1 s, 2 s, 4 s, doubling to at most 8 s.
- **`Retry-After`** from the API is honoured when it is 60 seconds or less: the SDK waits that long
  plus up to 25% at random, so parallel calls spread out instead of retrying at the same instant. A
  longer one ends the retries, and the call raises at once. With this default policy a malformed
  `Retry-After` means the usual wait.
- **Timeout budgets.** A `Retry-After` of 60 s can wait up to 75 s, so allow for the 25%: with the
  default two retries, that is up to 150 s of waiting on top of each attempt's own timeout.
- **Waiting for a token.** Calls that need a token while one is being requested wait for it, so
  with the defaults a login that keeps timing out can hold them for about three times the timeout.

**Your own policy.** With a urllib3 `Retry` of your own (`retries=Retry(...)`), running out of
retries still raises the matching exception (such as `RateLimitError`), and the login adds `POST` to
its allowed methods. Its `Retry-After` handling is urllib3's own (a malformed value raises
`AstradaConnectionError`, and there is no 60-second cap).

```python
patient_client = astrada.Astrada(environment="sandbox", timeout=120, retries=5)
quiet_client = astrada.Astrada(environment="sandbox", retries=0)
```

## Idempotency keys

These operations take the `Idempotency-Key` header:

- `client.enrollment_links.create`
- `client.enrollment_links.create_team_link`
- `client.network_bulk_enrollments.create`
- `client.network_bulk_enrollments.create_confirmation`
- `client.network_bulk_feeds.create`
- `client.subaccounts.create`
- `client.webhooks.create`

The SDK sends a new random key on each call to one of them and the same key on every retry of that
call; pass `idempotency_key=` to send your own. For 24 hours, a request repeated with the same key
gets the first request's status and body, with the `Idempotent-Replayed: true` header.

A `409` with code `IDEMPOTENCY_KEY_IN_FLIGHT` (the first request with that key is still running) is
retried too, under the same key: after 0.5 s, then 1 s with the default two retries (or after the
`Retry-After`, up to 60 s, plus up to 25% at random). The same key with a different body raises
`IdempotencyKeyReusedError` (a `422` with code `IDEMPOTENCY_KEY_REUSED`), which is never retried.
`response.idempotent_replayed` inside `astrada.capture_response()` tells a replay apart.

**Retrying a create yourself.** Do not wrap these creates in a retry loop of your own that lets each
attempt get a new key: each new key is a new create to the API, so a create that already ran can be
made a second time. Pass `idempotency_key=` and send the same key on each of your retries.

A key is 1 to 255 printable ASCII characters without spaces. Any other raises `ApiValueError` before
sending; a `client.<namespace>.api` method raises pydantic's `ValidationError` instead, as it does
for its other parameters.

**`IdempotencyKeyInFlightError` after the SDK's retries.** The first attempt with that key may still
be running: after an attempt that got no answer, the API holds the key for up to 60 seconds. Catch
it and try again later with the same `idempotency_key`; `e.code` is `IDEMPOTENCY_KEY_IN_FLIGHT`.

```python
import uuid

# One key per create: store it with your own record of the create, so a later retry sends it again.
webhook_key = str(uuid.uuid4())
try:
    created = client.webhooks.create(
        {
            "url": "https://example.com/astrada/webhooks",
            "eventTypes": ["transaction.created"],
            "subaccountId": str(subaccount_id),
        },
        idempotency_key=webhook_key,
    )
except astrada.IdempotencyKeyInFlightError as e:
    # The first attempt may still be running. Retry later with webhook_key, not a new key.
    print("Still running, retry later:", e.code, e.request_id)
```

## Operations that need banking:admin

A few Banking API methods (for example `client.bank_links.sync` and the bank subscription reads)
need the `banking:admin` scope. Their reference pages start with "Needs banking:admin".

If your API client does not have the scope, the API answers `403` and the method raises
`astrada.ScopeRequiredError`, a subclass of `ForbiddenError`, which names the scope in
`required_scope`. Ask Astrada to enable it if you need one of these operations. As with any `403`,
the resource may also not be your account's, so the message names the scope as the likely cause.

```python
try:
    client.bank_links.sync("enrollment_792dcb7d")
except astrada.ScopeRequiredError as e:
    print(e.operation, "needs", e.required_scope)
```

## Calling an endpoint the SDK doesn't wrap

If the API has an endpoint this version of the SDK has no method for, call it with
`client.request`. It returns the parsed JSON body, or None for an empty one. It:

- uses the client's login, environment and timeouts, and raises the same exceptions
  (`NotFoundError`, `ApiException` and the rest);
- retries a GET, PUT or DELETE on the same rules as the rest of the SDK, and never sends a POST or
  PATCH twice;
- gives every sandbox-only operation (listed from the sandbox API definition when the SDK is built,
  such as `DELETE /subaccounts/{id}`) and any `/simulate` path the same sandbox check as
  `client.sandbox`, and never retries the sandbox-only deletes;
- normalises the path once (`.` and `..` resolved, repeated slashes dropped; a raw `?`, `#`, `\`,
  space or control character, or an encoded `/`, `\`, `.`, `?`, `#` or control character,
  refused), and runs the checks on the path that is sent.

```python
cards_json = client.request("GET", "/cards", query={"limit": 5})
print(len(cards_json["_embedded"]["cards"]))
```

## Testing your code

`astrada.testing.MockAstrada` gives you a client whose calls never leave your process. Every
method answers with the example from the API definition (regenerated with each SDK release, so it
follows the API), and you can set the answer of any operation, by its name in the API reference
(`get_subaccount`, `list_subaccounts`):

```python
from astrada.testing import MockAstrada

with MockAstrada() as mock:
    mock.respond(
        "get_subaccount", status=404, body={"title": "Not Found", "detail": "No such subaccount"}
    )
    try:
        mock.client.subaccounts.get("3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b")
    except astrada.NotFoundError:
        print("handled the 404")

    mocked = mock.client.subaccounts.list()  # the definition's example
    print(len(mocked.items), "subaccount(s);", mock.calls[-1])
```

`mock.respond(name, handler=...)` takes a function of the recorded call for answers that depend
on the request, `mock.calls` lists what was sent, and `mock.refuse_login()` makes the next login
fail. Pass your own client (`MockAstrada(client)`) to answer for one your code already made.

To run a mock HTTP server instead (for a whole app, or to try requests by hand), serve the API
definition with [Prism](https://github.com/stoplightio/prism):

```sh
npx @stoplight/prism-cli mock https://raw.githubusercontent.com/FidelLimited/astrada-python/main/test/standin/openapi-main.json
```

and point a client at it (Prism has no login, so pass any token):

```python
prism_client = astrada.Astrada(
    environment="sandbox", base_url="http://127.0.0.1:4010", access_token="test"
)
```

The Banking API and the sandbox definitions are next to it (`openapi-banking.json`,
`openapi-sandbox.json`).

## Type checking

The package is typed (`py.typed`), and the samples in this README pass `mypy --strict` (the SDK's
CI checks them). Building a model with its Python field names
(`astrada.SubaccountUpdateParams(name="Shop")`) needs the pydantic mypy plugin, because the models
read the API's field names as aliases; add it to your mypy configuration:

```ini
[mypy]
plugins = pydantic.mypy
```

Without the plugin, pass a dict with the API's field names instead (every method that takes a body
accepts one), or build the model with `Model.from_dict({...})`. `list` returns `Page[T]` and
`list_all` returns `Iterator[T]` of the namespace's model, and a webhook handler registered with
`on(astrada.EventType.TRANSACTION_CREATED)` (or the string `"transaction.created"`) is typed
`WebhookEvent[Transaction]`.

Two things mypy flags with the enums (see [Enums](#enums)): with `strict_equality`, a string literal
compared with a member (`"SETTLED" == TransactionStatus.SETTLED`) is a non-overlapping comparison,
so compare the field instead; and a dict keyed by an enum class (`Dict[MessageType, int]`) cannot
be indexed with a `str` field, so key such dicts by `str`.

The type hints follow the API definition, so a field it requires has no `Optional` (`Subaccount.name`
is `str`). A response that leaves such a field out still reads it as `None` (see [Errors](#errors)),
so code that mypy accepts can meet `None` there. Make the client with `strict=True` to get
`ResponseValidationError` for such a response instead.

## Banking API

The Banking API (bank links, bank accounts, bank subscriptions, bank transactions and transaction
matches) has the same namespaces as the card APIs:

```python
bank_links = client.bank_links.list(limit=10)
for each_bank_link in bank_links.items:
    print(each_bank_link.id, each_bank_link.state)
```

## Upgrading from 2.x

3.0 adds namespaces with short method names and changes how some data is read. The login and the
sandbox check work as before. Most 2.x code keeps running, with a `DeprecationWarning` for each old
name it uses; these changes need a look:

- **Each API area is a namespace with short method names.** Call `client.<namespace>.<method>`:
  `client.subaccounts.list(limit=10)`, `client.subaccounts.get(id)`, `client.webhooks.create({...})`,
  `client.enrollment_links.revoke(id)`. The full list is under [Reference](#reference).
- **Filters are keyword-only, and so is an id that filters a list.** Pass them by name:
  `client.transactions.list(card_id=..., order="asc")`,
  `client.card_verifications.list(card_id=...)` and
  `client.enrollment_links.list(subaccount_id=...)`. A positional argument raises `TypeError`
  (2.x's `list_card_verifications(card_id)` took the id positionally, and still does). An id that
  is part of the path stays positional, as in `client.subaccounts.get(id)`,
  `client.bank_transactions.list(subaccount_id)` and
  `client.transaction_matches.list(subaccount_id)`.
- **Namespaces are plural.** Use the plural names: `client.card` is `client.cards`,
  `client.card_subscription` is `client.card_subscriptions` and `client.card_verification` is
  `client.card_verifications`. The Banking API groups moved up: `client.banking.bank_links` is
  `client.bank_links`, and the same for `bank_accounts`, `bank_subscriptions`, `bank_transactions`
  and `transaction_matches`.
- **Every list returns a `Page`.** Read `items`, `has_more` and `next_cursor` (pass it as
  `cursor=`), whatever the endpoint's own JSON looks like; `page.raw` is the list model of 2.x.
  Every namespace with a list has `list_all`, which reads every page.
- **Ids are checked before sending.** Pass ids as `str` or `uuid.UUID`; a malformed id raises
  `ApiValueError` naming the argument, before anything is sent. Request bodies are the model or a
  dict with the API's field names.
- **A create whose result is one of several shapes returns that shape.** Check it with
  `isinstance`. `client.network_bulk_feeds.create` and `client.bank_accounts.update` take the
  variant itself (`NetworkBulkFeedCreateVisa`, `BankAccountDisconnect`) or a dict.
- **A field that is one of several plain values reads as the value itself.** Use the value itself:
  a subaccount configuration's `countries` in a create is the list of codes or `"*"` (2.x gave a
  wrapper with `actual_instance`); the country check still runs on a value you send. A match
  reason's `card_value` and `bank_value` are a number or a string (2.x typed them `str`).
- **`CardSubscriptionUpdateParams.state` is required.** Pass a `state` to
  `client.card_subscriptions.update`. The API definition now requires it, so a call without one
  raises `ApiValueError` before sending (2.x let you leave it out).
- **Errors have the names the three Astrada SDKs share.** Catch the new names: `NotFoundException`
  is `NotFoundError`, `BadRequestException` is `BadRequestError`, `ServiceException` is
  `ServerError`, `ApiConnectionError` is `AstradaConnectionError` (a timeout is its subclass
  `AstradaTimeoutError`), and the others the same way. `AstradaError` is the base of every error a
  call raises (see [Errors](#errors)). `e.errors` is `e.items` and `RateLimitError.retry_after` is
  `retry_after_seconds`.
- **An error's message ends with both ids.** Check any code that compares `str(e)`. Once a call was
  sent, the message ends with `Request id: <request id> (correlation id <id>)`, with `none` when
  the answer had no request id; 2.x added a `Request id:` line only when there was one.
- **`to_dict()` keeps `null` apart from a missing field.** Expect `null` only where the body had
  `null`. A model written back with `to_dict()` or `to_json_dict()` keeps `null` where the body had
  `null` and leaves out what it left out (2.x wrote `null` for missing fields and dropped some
  `null`s). When you build a model, a field you pass as `None` is sent as `null`; leave it out to
  not send it.
- **A required field a response leaves out is read as `None`.** Make the client with `strict=True`
  to keep the 2.x error: 2.x raised `ResponseValidationError`, which `strict=True` on the client
  still does (see [Errors](#errors)). A webhook body is read the same way: `event.data` is the
  model with `None` in that field, where 2.x marked the event `unreadable`
  (`astrada.WebhookHandler(secret, strict=True)` keeps the 2.x behaviour).
- **Every required parameter is checked before sending.** Pass every required value; a missing one
  raises `ApiValueError` naming it, before anything is sent.
  - This covers a path or required query parameter, a required body (`client.subaccounts.create`
    needs its body) and the body's required fields (for a body with several shapes, the field that
    picks the shape, then that shape's fields). A required body field set to `None` counts as
    missing.
  - A model's own `from_dict` is unchanged: it reads a missing nullable field as `None`, as a
    response read does.
- **`verify_webhook` refuses a body that does not fit its type header.** Catch
  `WebhookEventTypeMismatchError` before `WebhookVerificationError`, keep a copy and answer `2xx`
  (see [Receive webhooks](#receive-webhooks)); a retry would send the same delivery.
  - 2.x accepted any `webhook-event-type`. Now `verify_webhook` (and `WebhookHandler.handle`)
    raises it when the body is not the kind of object the header's event type names, or when the
    body has a top-level `eventType` that differs from the header.
  - It is a `WebhookVerificationError`, so an endpoint written for 2.x answers `400` to it.
  - A signed body that is not JSON raises `WebhookNotJsonError`: keep it and answer `2xx`, as a
    retry would send the same bytes. It is a `WebhookPayloadError` and also a
    `WebhookVerificationError` (what 2.x and 3.0.0 to 3.0.2 raised), so an endpoint that answers
    `400` to those keeps working; catch it first.
  - Event types newer than the SDK still pass. When the body has an `eventType`, `event.type` is
    that value.
- **`408` is retried like `429` and `5xx`.** A `GET`, `HEAD`, `PUT`, `DELETE` or `OPTIONS` call
  that gets a `408` is now retried twice before it raises.

New in 3.0 and not breaking: `astrada.WebhookHandler` calls a typed handler per event type,
`astrada.sign_test_webhook` signs test deliveries for your own tests, and every call sends an
`x-correlation-id` (see [Contacting support](#contacting-support)).

The 2.x names still work and warn with a `DeprecationWarning` (run your tests with
`-W error::DeprecationWarning` to find them): the old namespaces, the generated method names on the
new ones (`client.subaccounts.list_subaccounts`), the old error names and the old error attribute
names. `client.<namespace>.api` is the generated class itself, without a warning.

Coming from 1.x (the `astrada_api` package)? Read the [2.0 upgrade
guide](https://github.com/FidelLimited/astrada-python/blob/v2.0.2/README.md#upgrading-from-1x)
first, then this one.

## Reference

The full reference, built from the code, is at
[fidellimited.github.io/astrada-python](https://fidellimited.github.io/astrada-python/astrada.html).
Each method is also described on the API reference at
[docs.astrada.co/reference](https://docs.astrada.co/reference).

For AI agents and other tools, the same site serves
[llms.txt](https://fidellimited.github.io/astrada-python/llms.txt) (an index of markdown copies of this README's
sections and of the reference, in the llmstxt.org format) and
[llms-full.txt](https://fidellimited.github.io/astrada-python/llms-full.txt) (all of it in one file), built with
the HTML from the same sources.

<!-- namespace-table:start (written by scripts/namespace_table.py; test/test_v3_layer.py checks it) -->

| Method | HTTP request |
|---|---|
| `client.bank_accounts.get` | `GET /bank-accounts/{bankAccountId}` |
| `client.bank_accounts.list` | `GET /bank-accounts` |
| `client.bank_accounts.list_all` | every page of `list` |
| `client.bank_accounts.update` | `PATCH /bank-accounts/{bankAccountId}` |
| `client.bank_accounts.delete` | `DELETE /bank-accounts/{bankAccountId}` |
| `client.bank_accounts.backfill` | `POST /bank-accounts/{bankAccountId}/backfill` |
| `client.bank_accounts.refresh` | `POST /bank-accounts/{bankAccountId}/refresh` |
| `client.bank_accounts.refresh_transactions` | `POST /bank-accounts/{bankAccountId}/transactions/refresh` |
| `client.bank_accounts.link_enrolled_cards` | `POST /bank-accounts/link-enrolled-cards` |
| `client.bank_accounts.run_maintenance` | `POST /bank-accounts/maintenance` |
| `client.bank_links.create` | `POST /bank-links` |
| `client.bank_links.get` | `GET /bank-links/{bankLinkId}` |
| `client.bank_links.list` | `GET /bank-links` |
| `client.bank_links.list_all` | every page of `list` |
| `client.bank_links.update` | `PATCH /bank-links/{bankLinkId}` |
| `client.bank_links.delete` | `DELETE /bank-links/{bankLinkId}` |
| `client.bank_links.sync` | `POST /bank-links/{bankLinkId}/sync` |
| `client.bank_subscriptions.get` | `GET /bank-subscriptions/{bankSubscriptionId}` |
| `client.bank_subscriptions.get_by_connection` | `GET /bank-subscriptions/by-connection/{connectionId}` |
| `client.bank_subscriptions.list` | `GET /bank-subscriptions` |
| `client.bank_subscriptions.list_all` | every page of `list` |
| `client.bank_transactions.get` | `GET /bank-transactions/{subaccountId}/{transactionId}` |
| `client.bank_transactions.list` | `GET /bank-transactions/{subaccountId}` |
| `client.bank_transactions.list_all` | every page of `list` |
| `client.bank_transactions.trigger_webhooks` | `POST /bank-transactions/{subaccountId}/webhooks` |
| `client.bin_lookup.lookup` | `GET /bin-lookup` |
| `client.card_subscriptions.list` | `GET /card-subscriptions` |
| `client.card_subscriptions.list_all` | every page of `list` |
| `client.card_subscriptions.get` | `GET /card-subscriptions/{subscriptionId}` |
| `client.card_subscriptions.update` | `PATCH /card-subscriptions/{subscriptionId}` |
| `client.card_verifications.list` | `GET /card-verifications/3ds` |
| `client.card_verifications.list_all` | every page of `list` |
| `client.card_verifications.get` | `GET /card-verifications/3ds/{verificationId}` |
| `client.card_verifications.unlock_attempts` | `POST /card-verifications/unlock` |
| `client.cards.list` | `GET /cards` |
| `client.cards.list_all` | every page of `list` |
| `client.cards.get` | `GET /cards/{cardId}` |
| `client.cards.get_cardholder` | `GET /cards/{cardId}/cardholder` |
| `client.cards.update_cardholder` | `PATCH /cards/{cardId}/cardholder` |
| `client.enrollment_links.create` | `POST /enrollment-links` |
| `client.enrollment_links.create_team_link` | `POST /subaccounts/{subaccountId}/team-link` |
| `client.enrollment_links.get` | `GET /enrollment-links/{linkId}` |
| `client.enrollment_links.list` | `GET /enrollment-links` |
| `client.enrollment_links.list_all` | every page of `list` |
| `client.enrollment_links.revoke` | `POST /enrollment-links/{linkId}/revoke` |
| `client.enrollment_methods.get` | `POST /enrollment-methods` |
| `client.network_bulk_enrollments.create` | `POST /network-bulk-enrollments` |
| `client.network_bulk_enrollments.create_confirmation` | `POST /network-bulk-confirmations` |
| `client.network_bulk_enrollments.get` | `GET /network-bulk-enrollments/{networkBulkEnrollmentId}` |
| `client.network_bulk_enrollments.get_open` | `GET /network-bulk-enrollments/open` |
| `client.network_bulk_feeds.create` | `POST /network-bulk-feeds` |
| `client.network_bulk_feeds.get` | `GET /network-bulk-feeds/{networkBulkFeedId}` |
| `client.network_bulk_feeds.list` | `GET /network-bulk-feeds` |
| `client.network_bulk_feeds.list_all` | every page of `list` |
| `client.network_bulk_feeds.update` | `PATCH /network-bulk-feeds/{networkBulkFeedId}` |
| `client.subaccounts.list` | `GET /subaccounts` |
| `client.subaccounts.list_all` | every page of `list` |
| `client.subaccounts.get` | `GET /subaccounts/{subaccountId}` |
| `client.subaccounts.create` | `POST /subaccounts` |
| `client.subaccounts.update` | `PATCH /subaccounts/{subaccountId}` |
| `client.transaction_matches.get` | `GET /transaction-matches/{subaccountId}/{transactionMatchId}` |
| `client.transaction_matches.list` | `GET /transaction-matches/{subaccountId}` |
| `client.transaction_matches.list_all` | every page of `list` |
| `client.transaction_messages.get` | `GET /transaction-messages/{transactionMessageId}` |
| `client.transaction_messages.get_raw` | `GET /transaction-messages/{transactionMessageId}/raw` |
| `client.transactions.get` | `GET /transactions/{transactionId}` |
| `client.transactions.list` | `GET /transactions` |
| `client.transactions.list_all` | every page of `list` |
| `client.transactions.messages` | `GET /transaction-messages/{transactionMessageId}` per message link |
| `client.webhooks.create` | `POST /webhooks` |
| `client.webhooks.get` | `GET /webhooks/{webhookId}` |
| `client.webhooks.list` | `GET /webhooks` |
| `client.webhooks.list_all` | every page of `list` |
| `client.webhooks.update` | `PATCH /webhooks/{webhookId}` |
| `client.webhooks.delete` | `DELETE /webhooks/{webhookId}` |

<!-- namespace-table:end -->

Each namespace's `api` is the generated class under it, with one method per operation (documented in
[docs/](https://github.com/FidelLimited/astrada-python/tree/main/docs), one page per class such as `SubaccountsApi.md`, and the Banking API's in
[docs/banking/](https://github.com/FidelLimited/astrada-python/tree/main/docs/banking)); the sandbox
methods (`client.sandbox`) are listed in
[docs/sandbox/README.md](https://github.com/FidelLimited/astrada-python/blob/main/docs/sandbox/README.md).

## Versions

Releases follow semantic versioning; [CHANGELOG.md](https://github.com/FidelLimited/astrada-python/blob/main/CHANGELOG.md)
lists what each one changed. `astrada.__version__` is the installed version, and every request
sends it in the `User-Agent` header (`astrada-python/<version>`).
