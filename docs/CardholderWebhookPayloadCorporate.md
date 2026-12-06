# CardholderWebhookPayloadCorporate


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**alternative_employee_id** | **str** |  | 
**employee_id** | **str** |  | 
**id** | **str** | The company ID, as on the Cardholder resource. | 
**legal_entity** | [**CardholderCorporateLegalEntity**](CardholderCorporateLegalEntity.md) |  | [optional] 
**network_token** | **str** | The network token of a tokenized American Express card. Absent for other cards, never null. | [optional] 

## Example

```python
from astrada.models.cardholder_webhook_payload_corporate import CardholderWebhookPayloadCorporate

body = {'alternativeEmployeeId': 'standin',
        'employeeId': 'standin',
        'id': 'standin',
        'legalEntity': {'id': 'x', 'name': 'x'},
        'networkToken': 'standin'}
# Read a CardholderWebhookPayloadCorporate from a JSON body as the API sends it (the dict json.loads gives).
cardholder_webhook_payload_corporate = CardholderWebhookPayloadCorporate.from_dict(body)
assert cardholder_webhook_payload_corporate is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(cardholder_webhook_payload_corporate.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


