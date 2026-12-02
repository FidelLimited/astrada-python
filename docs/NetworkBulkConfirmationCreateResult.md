# NetworkBulkConfirmationCreateResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The unique identifier of the open confirmation request. | 
**request_id** | **str** | The &#x60;requestId&#x60; this request sent. It is never the &#x60;requestId&#x60; the open request was stored under. | 
**subaccount_id** | **str** | The subaccount of the open request, the same as the request&#39;s. | 
**network** | **str** (`astrada.NetworkCode`) | The network of the open request, the same as the request&#39;s. | 
**bin** | **str** | The first 8 digits of the card, exactly as submitted. | 
**grade** | **str** (`astrada.BulkLikelihood`) | The bulk likelihood grade the client saw for this BIN, as sent on the create request. &#x60;unchecked&#x60; when the request had no grade because it could not be determined. | 
**bin_info** | [**NetworkBulkConfirmationBinInfo**](NetworkBulkConfirmationBinInfo.md) |  | 
**company** | [**NetworkBulkConfirmationCompany**](NetworkBulkConfirmationCompany.md) |  | 
**card_admin** | [**NetworkBulkConfirmationCardAdmin**](NetworkBulkConfirmationCardAdmin.md) |  | 
**bank_contact** | [**NetworkBulkBankContact**](NetworkBulkBankContact.md) |  | 
**state** | **str** | The state of the open request. &#x60;requested&#x60; is the only state for now. | 
**customer_reference_id** | **str** | An optional id passed by the customer to associate a context with the confirmation. &#x60;null&#x60; when not provided. | 
**created_at** | **datetime** | When the open request was created, in UTC, following ISO 8601 format. Its 30-day window counts from this time. | 
**already_open** | **bool** | Always &#x60;true&#x60;. Tells this summary apart from the full confirmation. | 

## Example

```python
from astrada.models.network_bulk_confirmation_create_result import NetworkBulkConfirmationCreateResult

body = {'bankContact': {'email': 'someone@example.com', 'name': 'standin'},
        'bin': 'x',
        'binInfo': {'fundingType': 'standin',
                    'issuerCountry': 'standin',
                    'issuerName': 'standin',
                    'type': 'standin'},
        'cardAdmin': {'email': 'someone@example.com', 'name': 'standin'},
        'company': {'legalName': 'standin'},
        'createdAt': '2026-01-15T10:00:00Z',
        'customerReferenceId': 'standin',
        'grade': 'proven',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'network': 'AMEX',
        'requestId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'state': 'requested',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a NetworkBulkConfirmationCreateResult from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_confirmation_create_result = NetworkBulkConfirmationCreateResult.from_dict(body)
assert network_bulk_confirmation_create_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_confirmation_create_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


