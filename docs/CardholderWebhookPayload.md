# CardholderWebhookPayload

Body of `cardholder.updated`: the card's current cardholder details, with the ids they belong to. Fields the producer adds later are passed through, so ignore unknown keys. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**CardholderWebhookPayloadLinks**](CardholderWebhookPayloadLinks.md) |  | 
**account_id** | **str** | The account the card belongs to. | 
**subaccount_id** | **str** | The subaccount the card belongs to. | 
**card_id** | **str** | The card whose cardholder changed. | 
**corporate** | [**CardholderWebhookPayloadCorporate**](CardholderWebhookPayloadCorporate.md) |  | 
**first_name** | **str** |  | 
**last_name** | **str** |  | 
**email** | **str** |  | 
**postal_code** | **str** |  | 
**created_at** | **datetime** | Date and time when the cardholder was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when the cardholder was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.cardholder_webhook_payload import CardholderWebhookPayload

body = {'_links': {'card': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'},
                   'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'corporate': {'alternativeEmployeeId': 'standin',
                      'employeeId': 'standin',
                      'id': 'standin',
                      'legalEntity': {'id': 'x', 'name': 'x'},
                      'networkToken': 'standin'},
        'createdAt': '2026-01-15T10:00:00Z',
        'email': 'standin',
        'firstName': 'standin',
        'lastName': 'standin',
        'postalCode': 'standin',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a CardholderWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
cardholder_webhook_payload = CardholderWebhookPayload.from_dict(body)
assert cardholder_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(cardholder_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


