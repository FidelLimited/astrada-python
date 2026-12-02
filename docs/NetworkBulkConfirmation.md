# NetworkBulkConfirmation


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The unique identifier of this network bulk confirmation. | 
**request_id** | **str** | The idempotency key sent on the create request, unique per account. | 
**subaccount_id** | **str** | The unique identifier of the subaccount the card program belongs to. | 
**network** | **str** (`astrada.NetworkCode`) | The network of the card program. | 
**bin** | **str** | The first 8 digits of the card, exactly as submitted. | 
**grade** | **str** (`astrada.BulkLikelihood`) | The bulk likelihood grade the client saw for this BIN, as sent on the create request. &#x60;unchecked&#x60; when the request had no grade because it could not be determined. | 
**bin_info** | [**NetworkBulkConfirmationBinInfo**](NetworkBulkConfirmationBinInfo.md) |  | 
**company** | [**NetworkBulkConfirmationCompany**](NetworkBulkConfirmationCompany.md) |  | 
**card_admin** | [**NetworkBulkConfirmationCardAdmin**](NetworkBulkConfirmationCardAdmin.md) |  | 
**bank_contact** | [**NetworkBulkBankContact**](NetworkBulkBankContact.md) |  | 
**state** | **str** | The state of the confirmation. &#x60;requested&#x60; is the only state for now. | 
**customer_reference_id** | **str** | An optional id passed by the customer to associate a context with the confirmation. &#x60;null&#x60; when not provided. | 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.network_bulk_confirmation import NetworkBulkConfirmation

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
# Read a NetworkBulkConfirmation from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_confirmation = NetworkBulkConfirmation.from_dict(body)
assert network_bulk_confirmation is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_confirmation.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


