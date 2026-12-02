# EnrollmentLinkSession

A session started from an enrollment link, as the hosted page ran it.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The session&#39;s identifier. | 
**state** | **str** (`astrada.EnrollmentLinkSessionState`) | - &#x60;open&#x60;: started and not yet completed. - &#x60;completed&#x60;: the page reported the session&#39;s outcome. - &#x60;expired&#x60;: an open session past &#x60;expiresAt&#x60;. It can no longer complete.  | 
**started_at** | **datetime** |  | 
**expires_at** | **datetime** | 60 minutes after &#x60;startedAt&#x60;. | 
**completed_at** | **datetime** |  | [optional] 
**outcome** | [**EnrollmentLinkSessionOutcome**](EnrollmentLinkSessionOutcome.md) |  | [optional] 

## Example

```python
from astrada.models.enrollment_link_session import EnrollmentLinkSession

body = {'completedAt': '2026-01-15T10:00:00Z',
        'expiresAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'outcome': {'bankLinkIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                    'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                    'subscriptionIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                    'summary': {}},
        'startedAt': '2026-01-15T10:00:00Z',
        'state': 'open'}
# Read a EnrollmentLinkSession from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_session = EnrollmentLinkSession.from_dict(body)
assert enrollment_link_session is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_session.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


