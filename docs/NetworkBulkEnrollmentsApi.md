# astrada.NetworkBulkEnrollmentsApi

All URIs are relative to *https://api.astrada.co*

Method | HTTP request | Description
------------- | ------------- | -------------
[**create_network_bulk_confirmation**](NetworkBulkEnrollmentsApi.md#create_network_bulk_confirmation) | **POST** /network-bulk-confirmations | Create network bulk confirmation
[**create_network_bulk_enrollment**](NetworkBulkEnrollmentsApi.md#create_network_bulk_enrollment) | **POST** /network-bulk-enrollments | Create network bulk enrollment
[**get_network_bulk_enrollment**](NetworkBulkEnrollmentsApi.md#get_network_bulk_enrollment) | **GET** /network-bulk-enrollments/{networkBulkEnrollmentId} | Retrieve a network bulk enrollment
[**get_open_network_bulk_enrollment**](NetworkBulkEnrollmentsApi.md#get_open_network_bulk_enrollment) | **GET** /network-bulk-enrollments/open | Check for an open network bulk enrollment


# **create_network_bulk_confirmation**
> NetworkBulkConfirmationCreateResult create_network_bulk_confirmation(network_bulk_confirmation_create_params, idempotency_key=idempotency_key)

Create network bulk confirmation

Asks Astrada to confirm that a card program can join a network bulk feed. Astrada
checks with the issuing bank and the network by hand, then emails the card program
admin with the answer. Unlike `POST /network-bulk-enrollments`, this is not a kickoff:
it does not start outreach to the bank and can never be linked to a feed. A validation
failure or an unknown subaccount answers `400`, as for the kickoff.

A program has one open confirmation request at a time. A program is the calling account,
the `subaccountId`, the `network` and the `bin`. Every stored request is open for 30 days
from its `createdAt`, as nothing closes a request yet. When the program already has an
open request that another request wrote, this request stores nothing and answers `200`
with that request's summary (`alreadyOpen: true`), whatever new `requestId` it sent. No
second request reaches Astrada. Two requests for one program sent at the same time store
one request between them.

Once a request is 30 days old it stops holding its program: nothing is written to it, and
the next request for the program is stored with `201` and reaches Astrada again.

The route answers these errors as `application/problem+json`, with `title` and `detail`:

| Status | When | `detail` |
| --- | --- | --- |
| `400` | The body does not pass validation. `errors` lists each field that failed. | `Request parameters are invalid` |
| `400` | `subaccountId` is not a subaccount of the calling account. | `The subaccount {subaccountId} was not found` |
| `403` | The token holds neither `network-bulk-enrollments:write` nor `network-bulk-feeds:write`. | `You do not have permission to access the requested resource` |
| `500` | The request could not be completed. | `An unexpected error occurred` or `The server encountered an unexpected condition that prevented it from fulfilling the request` |


### Example

* OAuth Authentication (main-auth):
```python
import os

import astrada
from astrada.models.network_bulk_confirmation_create_params import NetworkBulkConfirmationCreateParams
from astrada.models.network_bulk_confirmation_create_result import NetworkBulkConfirmationCreateResult

client = astrada.Astrada(
    account_id=os.environ["ASTRADA_ACCOUNT_ID"],
    client_id=os.environ["ASTRADA_CLIENT_ID"],
    client_secret=os.environ["ASTRADA_CLIENT_SECRET"],
    environment="sandbox",  # or "production"
)
network_bulk_confirmation_create_params = (  # NetworkBulkConfirmationCreateParams
    {'requestId': 'c3f1a7e2-5b94-4d0a-8e6f-2a9d4b7c1e35',
     'subaccountId': '24c4f90d-ab3b-4f6e-8a1d-d251a4fcf34c',
     'network': 'MASTERCARD',
     'bin': '51075500',
     'grade': 'high',
     'binInfo': {'issuerName': 'Jack Henry And Associates',
                 'issuerCountry': 'USA',
                 'type': 'COMMERCIAL',
                 'fundingType': 'CREDIT'},
     'company': {'legalName': 'Vertex Industries, Inc.'},
     'cardAdmin': {'name': 'Dana Whitfield', 'email': 'dana.whitfield@vertexind.com'},
     'bankContact': {'name': 'Sam Lee', 'email': 'sam.lee@bank.example'},
     'customerReferenceId': 'ledgerly-customer-8842'}
)
idempotency_key = '9b2f6c1e-3d7a-4f0b-8e51-2a6d4c9f7e10'  # str (optional)

result = client.network_bulk_enrollments.api.create_network_bulk_confirmation(network_bulk_confirmation_create_params, idempotency_key=idempotency_key)
print(result)
```


### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **network_bulk_confirmation_create_params** | [**NetworkBulkConfirmationCreateParams**](NetworkBulkConfirmationCreateParams.md)|  | 
 **idempotency_key** | **str**| Optional. A unique value you choose for this create, so that sending the request again cannot create a second object. Use a new random UUID for each new create, and send the same key with the same body when you retry it.  For 24 hours after the first request, a request with the same key, method and path from the same account is not run again: it gets the first request&#39;s status and body, with the &#x60;Idempotent-Replayed: true&#x60; header. That includes a &#x60;4xx&#x60; answer, such as a &#x60;400&#x60; for a bad field: fix the body and send it with a new key. A first request that ended in a &#x60;429&#x60; or a &#x60;5xx&#x60; is not stored, so a retry runs the create again.  The same key with a different body answers &#x60;422&#x60; with code &#x60;IDEMPOTENCY_KEY_REUSED&#x60;. A retry that arrives while the first request is still running answers &#x60;409&#x60; with code &#x60;IDEMPOTENCY_KEY_IN_FLIGHT&#x60;; send it again after a second or two. After an attempt that got no answer (for example one that timed out), this &#x60;409&#x60; can last up to 60 seconds, until that attempt&#39;s lock on the key runs out.  At most 255 printable ASCII characters, without spaces; any other value answers &#x60;400&#x60; with code &#x60;IDEMPOTENCY_KEY_INVALID&#x60;. The backend SDKs send one on every create that lists this header and retry those creates with the same key. If Astrada cannot check the key, the request answers &#x60;503&#x60; without running; retry it with the same key.  | [optional] 

### Return type

[**NetworkBulkConfirmationCreateResult**](NetworkBulkConfirmationCreateResult.md)

### Authorization

[main-auth](../README.md#main-auth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | A stored confirmation request, returned unchanged, in one of two shapes:  - A confirmation with this &#x60;requestId&#x60; already exists: the full confirmation, as your   request wrote it. - The program already has an open request that another request wrote: its summary,   marked &#x60;alreadyOpen: true&#x60;, with the &#x60;requestId&#x60; this request sent. Names, emails,   bank contact, &#x60;binInfo&#x60; and &#x60;grade&#x60; are left out.  Both are plain JSON with no &#x60;_links&#x60;.  |  * Idempotent-Replayed -  <br>  |
**201** | Resource created. The program had no open request, so this request wrote one. Served as plain JSON rather than HAL, since a confirmation has no GET and so carries no &#x60;_links&#x60;. |  * Idempotent-Replayed -  <br>  |
**400** | The request failed validation, or the &#x60;Idempotency-Key&#x60; header is not a valid key (code &#x60;IDEMPOTENCY_KEY_INVALID&#x60;).  |  -  |
**401** | Authentication credentials were either missing or incorrect |  -  |
**403** | The token lacks a scope the call needs, or the request was refused (for example a card the subaccount does not accept); &#x60;errorCode&#x60; says which. |  -  |
**409** | A request with the same &#x60;Idempotency-Key&#x60; is still running. Nothing was done for this one. Send it again after a second or two.  |  -  |
**422** | The &#x60;Idempotency-Key&#x60; was already used, within the last 24 hours, for a request with a different body. Nothing was created. Use a new key for a new create.  |  -  |
**500** | The server encountered an unexpected condition that prevented it from fulfilling the request |  -  |
**503** | Service unavailable. The operation is temporarily disabled or a dependency failed; retry later. |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **create_network_bulk_enrollment**
> NetworkBulkEnrollmentCreateResult create_network_bulk_enrollment(network_bulk_enrollment_create_params, idempotency_key=idempotency_key)

Create network bulk enrollment

Starts a bulk enrollment kickoff for a whole card program. The request records the
company, the card program admin, an optional bank contact and program size, and the
admin's consent, and Astrada's onboarding team takes it from there with the issuing
bank. The Unified Enrollment SDK calls this endpoint when an admin sends the bulk
kickoff form (in SDK v1, with `bulkFlow: "kickoff"`); you can also call it directly.

Nothing is enrolled yet at this point. Once the bank has issued the network
reference, register the feed with `POST /network-bulk-feeds` and pass this
enrollment's `id` as `networkBulkEnrollmentId`; the enrollment then moves to
`feed-created` and links to the feed.

The subaccount must belong to the calling account. The BIN's bulk eligibility is not
re-checked here. A validation failure or an unknown subaccount answers `400`.

A program has one open kickoff at a time. A program is the calling account, the
`subaccountId`, the `network` and the first 8 digits of the `bin`; a `bin` shorter than
8 digits matches only a kickoff with exactly the same digits. A kickoff is open while it
is `requested` and was created less than 90 days ago, or while it is `feed-created` and
its feed is live (not `failed` or `deactivated`, and not deleted), at any age. When the
program already has an open kickoff that another request wrote, this request stores no
second kickoff and answers `200` with that kickoff's summary (`alreadyOpen: true`),
whatever new `requestId` it sent, or none. Astrada keeps the card admin named in this
request with the open kickoff, so its onboarding team knows who else is waiting, and the
open kickoff stays the only one they work on. A repeat of the same `requestId` is kept once.
`GET /network-bulk-enrollments/open` answers the same question before the form.
Two kickoffs for one program sent at the same time store one kickoff between them.

The 90 days count from the kickoff's `createdAt`. Once a `requested` kickoff is 90 days
old it stops holding its program: nothing is written to it, it keeps its state and can
still be read, and the next kickoff for the program is created with `201`. A `cancelled`
kickoff, or one whose feed failed, was deactivated or was deleted, does not hold its
program either.

Requires the `network-bulk-enrollments:write` scope. Tokens that only hold
`network-bulk-feeds:write` are still accepted, so existing integrations keep working.


### Example

* OAuth Authentication (main-auth):
```python
import os

import astrada
from astrada.models.network_bulk_enrollment_create_params import NetworkBulkEnrollmentCreateParams
from astrada.models.network_bulk_enrollment_create_result import NetworkBulkEnrollmentCreateResult

client = astrada.Astrada(
    account_id=os.environ["ASTRADA_ACCOUNT_ID"],
    client_id=os.environ["ASTRADA_CLIENT_ID"],
    client_secret=os.environ["ASTRADA_CLIENT_SECRET"],
    environment="sandbox",  # or "production"
)
network_bulk_enrollment_create_params = (  # NetworkBulkEnrollmentCreateParams
    {'requestId': '3f8a1c52-7d4e-4b19-9c06-5e2b8d7a9f14',
     'subaccountId': '24c4f90d-ab3b-4f6e-8a1d-d251a4fcf34c',
     'network': 'MASTERCARD',
     'bin': '51075500',
     'binInfo': {'issuerName': 'Example Bank',
                 'issuerCountry': 'USA',
                 'type': 'COMMERCIAL',
                 'fundingType': 'CREDIT'},
     'company': {'legalName': 'Vertex Industries, Inc.'},
     'cardAdmin': {'name': 'Dana Whitfield', 'email': 'dana.whitfield@vertexind.com'},
     'bankContact': {'name': 'Sam Lee', 'email': 'sam.lee@bank.example'},
     'cardCountBand': '251-1000',
     'cardCount': 400,
     'outreach': 'astrada',
     'consent': {'accepted': True, 'version': 'kickoff-consent-v2'},
     'customerReferenceId': 'ledgerly-customer-8842'}
)
idempotency_key = '9b2f6c1e-3d7a-4f0b-8e51-2a6d4c9f7e10'  # str (optional)

result = client.network_bulk_enrollments.api.create_network_bulk_enrollment(network_bulk_enrollment_create_params, idempotency_key=idempotency_key)
print(result)
```


### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **network_bulk_enrollment_create_params** | [**NetworkBulkEnrollmentCreateParams**](NetworkBulkEnrollmentCreateParams.md)|  | 
 **idempotency_key** | **str**| Optional. A unique value you choose for this create, so that sending the request again cannot create a second object. Use a new random UUID for each new create, and send the same key with the same body when you retry it.  For 24 hours after the first request, a request with the same key, method and path from the same account is not run again: it gets the first request&#39;s status and body, with the &#x60;Idempotent-Replayed: true&#x60; header. That includes a &#x60;4xx&#x60; answer, such as a &#x60;400&#x60; for a bad field: fix the body and send it with a new key. A first request that ended in a &#x60;429&#x60; or a &#x60;5xx&#x60; is not stored, so a retry runs the create again.  The same key with a different body answers &#x60;422&#x60; with code &#x60;IDEMPOTENCY_KEY_REUSED&#x60;. A retry that arrives while the first request is still running answers &#x60;409&#x60; with code &#x60;IDEMPOTENCY_KEY_IN_FLIGHT&#x60;; send it again after a second or two. After an attempt that got no answer (for example one that timed out), this &#x60;409&#x60; can last up to 60 seconds, until that attempt&#39;s lock on the key runs out.  At most 255 printable ASCII characters, without spaces; any other value answers &#x60;400&#x60; with code &#x60;IDEMPOTENCY_KEY_INVALID&#x60;. The backend SDKs send one on every create that lists this header and retry those creates with the same key. If Astrada cannot check the key, the request answers &#x60;503&#x60; without running; retry it with the same key.  | [optional] 

### Return type

[**NetworkBulkEnrollmentCreateResult**](NetworkBulkEnrollmentCreateResult.md)

### Authorization

[main-auth](../README.md#main-auth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/hal+json, application/problem+json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | A stored kickoff, returned unchanged, in one of two shapes:  - An enrollment with this &#x60;requestId&#x60; already exists: the full enrollment, as your   request wrote it. - The program already has an open kickoff that another request wrote: its summary,   marked &#x60;alreadyOpen: true&#x60;, with the &#x60;requestId&#x60; this request sent (&#x60;null&#x60; when it   sent none) and only the &#x60;self&#x60; link. Names, emails, bank contact, &#x60;binInfo&#x60;, consent   and outreach are left out.  |  * Idempotent-Replayed -  <br>  |
**201** | Resource created. The program had no open kickoff, so this request wrote one. |  * Idempotent-Replayed -  <br>  |
**400** | The request failed validation, or the &#x60;Idempotency-Key&#x60; header is not a valid key (code &#x60;IDEMPOTENCY_KEY_INVALID&#x60;).  |  -  |
**401** | Authentication credentials were either missing or incorrect |  -  |
**403** | The token lacks a scope the call needs, or the request was refused (for example a card the subaccount does not accept); &#x60;errorCode&#x60; says which. |  -  |
**409** | A request with the same &#x60;Idempotency-Key&#x60; is still running. Nothing was done for this one. Send it again after a second or two.  |  -  |
**422** | The &#x60;Idempotency-Key&#x60; was already used, within the last 24 hours, for a request with a different body. Nothing was created. Use a new key for a new create.  |  -  |
**500** | The server encountered an unexpected condition that prevented it from fulfilling the request |  -  |
**503** | Service unavailable. The operation is temporarily disabled or a dependency failed; retry later. |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_network_bulk_enrollment**
> NetworkBulkEnrollment get_network_bulk_enrollment(network_bulk_enrollment_id)

Retrieve a network bulk enrollment

Returns a network bulk enrollment by its identifier. Once a feed has been registered
with this enrollment's id on `POST /network-bulk-feeds`, the representation carries
`networkBulkFeedId` and a `networkBulkFeed` link. An enrollment that belongs to
another account answers `404`.

Requires the `network-bulk-enrollments:read` scope. Tokens that only hold
`network-bulk-feeds:read` are still accepted, so existing integrations keep working.


### Example

* OAuth Authentication (main-auth):
```python
import os

import astrada
from astrada.models.network_bulk_enrollment import NetworkBulkEnrollment

client = astrada.Astrada(
    account_id=os.environ["ASTRADA_ACCOUNT_ID"],
    client_id=os.environ["ASTRADA_CLIENT_ID"],
    client_secret=os.environ["ASTRADA_CLIENT_SECRET"],
    environment="sandbox",  # or "production"
)
network_bulk_enrollment_id = '9c1f0c4e-2f0e-4a9c-9a1b-0c1d2e3f4a5b'  # str

result = client.network_bulk_enrollments.api.get_network_bulk_enrollment(network_bulk_enrollment_id)
print(result)
```


### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **network_bulk_enrollment_id** | **str**|  | 

### Return type

[**NetworkBulkEnrollment**](NetworkBulkEnrollment.md)

### Authorization

[main-auth](../README.md#main-auth)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/hal+json, application/problem+json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful operation |  -  |
**400** | The server cannot or will not process the request due to something that is perceived to be a client error |  -  |
**401** | Authentication credentials were either missing or incorrect |  -  |
**403** | The token lacks a scope the call needs, or the request was refused (for example a card the subaccount does not accept); &#x60;errorCode&#x60; says which. |  -  |
**404** | The requested resource was not found on the server |  -  |
**500** | The server encountered an unexpected condition that prevented it from fulfilling the request |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_open_network_bulk_enrollment**
> NetworkBulkEnrollmentOpen get_open_network_bulk_enrollment(subaccount_id, network, bin)

Check for an open network bulk enrollment

Answers whether a card program already has an open bulk enrollment kickoff, before anyone
fills in the kickoff form. The Unified Enrollment SDK calls it while it looks up a card, and
shows "Already under way" instead of the program screen when the program has one; you can
also call it directly.

A program is the calling account, the `subaccountId`, the `network` and the card's first 8
digits (`bin`). The rule is the one `POST /network-bulk-enrollments` uses: a kickoff is open
while it is `requested` and was created less than 90 days ago, or while it is `feed-created`
and its feed is live, at any age. The account comes from the token, never from the query.

The answer carries only the open kickoff's `enrollmentId`, `state` and `requestedAt`. A
`bin` of more or fewer than 8 digits, a missing or unknown parameter, or an `accountId` in
the query answers `400`.

Requires the `network-bulk-enrollments:write` scope, the one the kickoff itself takes.
Tokens that only hold `network-bulk-feeds:write` are also accepted. A token with only a read
scope answers `403`.


### Example

* OAuth Authentication (main-auth):
```python
import os

import astrada
from astrada.models.network_bulk_enrollment_open import NetworkBulkEnrollmentOpen

client = astrada.Astrada(
    account_id=os.environ["ASTRADA_ACCOUNT_ID"],
    client_id=os.environ["ASTRADA_CLIENT_ID"],
    client_secret=os.environ["ASTRADA_CLIENT_SECRET"],
    environment="sandbox",  # or "production"
)
subaccount_id = '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'  # str
network = 'AMEX'  # str
bin = '41111111'  # str

result = client.network_bulk_enrollments.api.get_open_network_bulk_enrollment(subaccount_id, network, bin)
print(result)
```


### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **subaccount_id** | **str**| The subaccount of the card program. Must belong to the calling account to find anything. | 
 **network** | **str**| The card&#39;s network. | 
 **bin** | **str**| Exactly the card&#39;s first 8 digits. | 

### Return type

[**NetworkBulkEnrollmentOpen**](NetworkBulkEnrollmentOpen.md)

### Authorization

[main-auth](../README.md#main-auth)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Whether the program has an open kickoff. |  -  |
**400** | The server cannot or will not process the request due to something that is perceived to be a client error |  -  |
**401** | Authentication credentials were either missing or incorrect |  -  |
**403** | The token lacks a scope the call needs, or the request was refused (for example a card the subaccount does not accept); &#x60;errorCode&#x60; says which. |  -  |
**500** | The server encountered an unexpected condition that prevented it from fulfilling the request |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

