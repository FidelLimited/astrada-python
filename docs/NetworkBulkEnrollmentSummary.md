# NetworkBulkEnrollmentSummary

The `200` body of `POST /network-bulk-enrollments` when the request's program already has an open kickoff that another request wrote. A program is the calling account, the `subaccountId`, the `network` and the first 8 digits of the `bin`. The summary names the open kickoff and leaves out its contact details: no names, emails, bank contact, `binInfo`, consent or outreach. `alreadyOpen` is always `true` here, and the full enrollment never carries it, a replay of your own `requestId` included. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**NetworkBulkEnrollmentSummaryLinks**](NetworkBulkEnrollmentSummaryLinks.md) |  | 
**already_open** | **bool** | Always &#x60;true&#x60;. Tells this summary apart from the full enrollment. | 
**id** | **str** | The unique identifier of the open kickoff. | 
**subaccount_id** | **str** | The subaccount of the open kickoff, the same as the request&#39;s. | 
**network** | **str** (`astrada.NetworkCode`) | The network of the open kickoff, the same as the request&#39;s. | 
**state** | **str** (`astrada.NetworkBulkEnrollmentState`) | The open kickoff&#39;s state. &#x60;requested&#x60;: it was created less than 90 days ago and no feed has been registered against it yet. &#x60;feed-created&#x60;: a feed was registered against it and that feed is live.  | 
**network_bulk_feed_id** | **str** | The live feed registered against the open kickoff. &#x60;null&#x60; while the kickoff is &#x60;requested&#x60;. | 
**request_id** | **str** | The &#x60;requestId&#x60; this request sent, or &#x60;null&#x60; when it sent none. It is never the &#x60;requestId&#x60; the open kickoff was stored under.  | 
**created_at** | **datetime** | When the open kickoff was created, in UTC, following ISO 8601 format. Its 90-day window counts from this time. | 

## Example

```python
from astrada.models.network_bulk_enrollment_summary import NetworkBulkEnrollmentSummary

body = {'_links': {'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'alreadyOpen': True,
        'createdAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'network': 'AMEX',
        'networkBulkFeedId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'requestId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'state': 'requested',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a NetworkBulkEnrollmentSummary from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_summary = NetworkBulkEnrollmentSummary.from_dict(body)
assert network_bulk_enrollment_summary is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_summary.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


