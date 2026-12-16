# Changelog

## 3.6.1 (2026-12-16)

- fix(auth): samples list card-subscriptions:create only

## 3.6.0 (2026-12-16)

- feat(links): `returnUrl` on an enrollment link gives the hosted page's last screen a button back to your app
- feat(links): `startingPoint` on an enrollment link: `bank-setup` connects a company's bank, `card-and-bank` connects a card and then its bank
- fix(links): `bank_link_ids` on a link's outcome are strings, because a bank link id looks like `sdk_<uuid>` and reading one failed. If you compare them with a `UUID`, compare with a string instead
- docs(auth): an SDK client enrolls cards with `card-subscriptions:create`, which can't deactivate a card or change a bank account
- docs(banking): `PATCH /bank-accounts/{bankAccountId}` needs `card-subscriptions:write` as well as `banking:write`

## 3.5.5 (2026-12-16)

- Maintenance release.

## 3.5.4 (2026-12-12)

- fix(retry): add up to 25% random jitter on top of Retry-After

## 3.5.3 (2026-12-11)

- Maintenance release.

## 3.5.2 (2026-12-11)

- Maintenance release.

## 3.5.1 (2026-12-11)

- Maintenance release.

## 3.5.0 (2026-12-08)

- feat: read message ids and expanded resources without _links

## 3.4.2 (2026-12-06)

- fix: update SDK from api-spec 2f61cd127e8d

## 3.4.1 (2026-12-06)

- Maintenance release.

## 3.4.0 (2026-12-06)

- feat: type every webhook event's payload

## 3.3.2 (2026-12-06)

- fix: read data without regular expressions

## 3.3.1 (2026-12-06)

- fix: update SDK from api-spec 6edfb7759bde

## 3.3.0 (2026-12-06)

- feat: update SDK from api-spec 838ee0794cfe

## 3.2.3 (2026-12-06)

- Maintenance release.

## 3.2.2 (2026-12-05)

- Maintenance release.

## 3.2.1 (2026-12-05)

- Maintenance release.

## 3.2.0 (2026-12-04)

- feat: retry 7 creates under one Idempotency-Key; new 400/409 body types

## 3.1.2 (2026-12-04)

- fix: check idempotency keys before sending; require pydantic 2.6.0

## 3.1.1 (2026-12-02)

- Maintenance release.

## 3.1.0 (2026-12-02)

- feat: enums for every API value set, idempotency keys (3.1.0)

## 3.0.4 (2026-12-01)

- fix: keep the OAuth error code in code
- fix: read real webhook shapes; non-JSON body is a payload error

## 3.0.2 (2026-12-01)

First public 3.x release (earlier 3.x versions were not published).

- fix: smoke job outside publish, first-major changelog lead

### Breaking changes

What to change is in [Upgrading from 2.x](https://github.com/FidelLimited/astrada-python/blob/v3.0.2/README.md#upgrading-from-2x). In short:

- Each API area is a namespace with short method names
- Filters are keyword-only, and so is an id that filters a list
- Namespaces are plural
- Every list returns a `Page`
- Ids are checked before sending
- A create whose result is one of several shapes returns that shape
- A field that is one of several plain values reads as the value itself
- `CardSubscriptionUpdateParams.state` is required
- Errors have the names the three Astrada SDKs share
- An error's message ends with both ids
- `to_dict()` keeps `null` apart from a missing field
- A required field a response leaves out is read as `None`
- Every required parameter is checked before sending
- `verify_webhook` refuses a body that does not fit its type header
- `408` is retried like `429` and `5xx`

## 2.0.2 (2026-11-30)

### Upgrade notes

After a `401` the client now logs in again and repeats the call once. A `2xx` body that does not
match the SDK's model now raises `ResponseValidationError` (a subclass of `ApiException`, naming the field), where it
used to raise pydantic's `ValidationError` (a `ValueError`): if you catch `ValueError` around API calls, catch
`ApiException` instead. Unknown fields in a response are now kept in most models' `additional_properties` (the README lists the exceptions), and
`to_dict()` / `to_json_dict()` include them, where 2.0.1 dropped them.

### Changes

- fix: log in again and repeat a call once after a `401`.
- fix: read real API responses that differ from the definition, such as a link sent as a bare path instead of
  `{"href": ...}`.
- feat: `ResponseValidationError` names the field that failed (see the upgrade note).
- feat: `to_json_dict()` on models.
- feat: unknown response fields are kept in `additional_properties` (see the upgrade notes).
- feat: `environment` accepts the `Environment` constants as well as `"sandbox"` and `"production"`.
- fix: `.code` reads the API's `errorCode` as well as `code`.

## 2.0.1 (2026-11-25)

- fix(docs): serve llms.txt and markdown pages with the reference site

## 2.0.0 (2026-11-25)

- feat!: Python SDK 2.0.0, one client, typed errors, sandbox and mocks
