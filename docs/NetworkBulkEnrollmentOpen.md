# NetworkBulkEnrollmentOpen

Whether the card program has an open kickoff, the answer of `GET /network-bulk-enrollments/open`. When it has none, the body is `{ \"open\": false }` and nothing else. When it has one, the body carries only that kickoff's `enrollmentId`, `state` and `requestedAt`: no names, emails, bank contact, `binInfo`, consent or outreach, as the kickoff may have been sent by someone else. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**open** | **bool** | Whether the program has an open kickoff, by the same rule &#x60;POST /network-bulk-enrollments&#x60; uses. | 
**enrollment_id** | **str** | The open kickoff&#39;s identifier, the &#x60;id&#x60; that &#x60;POST /network-bulk-enrollments&#x60; answers with when it finds the same kickoff. Present only when &#x60;open&#x60; is &#x60;true&#x60;.  | [optional] 
**state** | **str** (`astrada.NetworkBulkEnrollmentState`) | The open kickoff&#39;s state. &#x60;requested&#x60;: it was created less than 90 days ago and no feed is registered yet. &#x60;feed-created&#x60;: its feed is registered and live. Present only when &#x60;open&#x60; is &#x60;true&#x60;.  | [optional] 
**requested_at** | **datetime** | When the open kickoff was created, in UTC, following ISO 8601 format. Present only when &#x60;open&#x60; is &#x60;true&#x60;.  | [optional] 

## Example

```python
from astrada.models.network_bulk_enrollment_open import NetworkBulkEnrollmentOpen

body = {'enrollmentId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'open': True,
        'requestedAt': '2026-01-15T10:00:00Z',
        'state': 'requested'}
# Read a NetworkBulkEnrollmentOpen from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_open = NetworkBulkEnrollmentOpen.from_dict(body)
assert network_bulk_enrollment_open is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_open.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


