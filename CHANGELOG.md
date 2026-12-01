# Changelog

## 3.0.3 (2026-12-01)

- `transactionmessage.created` webhooks are read again. They arrive without `_links`, and 3.0.2 refused every one.
- Strict mode reads real transaction messages without `_links`, and accepts a `_links.self` sent as a plain string.
- Webhook type checks follow what Astrada sends: bank transaction events no longer need `bankAccountId`, and a created match is recognised by `matches`.
- A signed webhook body that isn't JSON raises `WebhookNotJsonError`. It is a payload error and also a `WebhookVerificationError`, so 3.0.2 handlers still catch it.
- An empty date or date-time reads as `None`. Strict mode refuses one on a required field, and names the field.
- Banking error bodies put their status text ("Bad Request") in `title`, not `code`.
- README: "Upgrading from 2.x" moved to the end, and long sections split into lists and tables.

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
