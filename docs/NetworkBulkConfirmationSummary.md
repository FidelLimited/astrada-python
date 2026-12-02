# NetworkBulkConfirmationSummary

The `200` body of `POST /network-bulk-confirmations` when the request's program already has an open confirmation request that another request wrote. A program is the calling account, the `subaccountId`, the `network` and the `bin`. The summary names the open request and leaves out its contact details: no names, emails, bank contact, `binInfo` or `grade`. It is plain JSON with no `_links`, as a confirmation has no GET. `alreadyOpen` is always `true` here, and the full confirmation never carries it, a replay of your own `requestId` included. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**already_open** | **bool** | Always &#x60;true&#x60;. Tells this summary apart from the full confirmation. | 
**id** | **str** | The unique identifier of the open confirmation request. | 
**request_id** | **str** | The &#x60;requestId&#x60; this request sent. It is never the &#x60;requestId&#x60; the open request was stored under. | 
**subaccount_id** | **str** | The subaccount of the open request, the same as the request&#39;s. | 
**network** | **str** (`astrada.NetworkCode`) | The network of the open request, the same as the request&#39;s. | 
**state** | **str** | The state of the open request. &#x60;requested&#x60; is the only state for now. | 
**created_at** | **datetime** | When the open request was created, in UTC, following ISO 8601 format. Its 30-day window counts from this time. | 

## Example

```python
from astrada.models.network_bulk_confirmation_summary import NetworkBulkConfirmationSummary

body = {'alreadyOpen': True,
        'createdAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'network': 'AMEX',
        'requestId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'state': 'requested',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a NetworkBulkConfirmationSummary from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_confirmation_summary = NetworkBulkConfirmationSummary.from_dict(body)
assert network_bulk_confirmation_summary is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_confirmation_summary.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


