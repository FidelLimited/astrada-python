# Changelog

## 3.0.0 (2026-12-01)

- feat!: Python SDK 3.0, namespaces, pages and idempotency (SHIP-7763)
- fix: keep offset-optional timestamps as datetimes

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
