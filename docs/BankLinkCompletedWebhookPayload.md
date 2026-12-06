# BankLinkCompletedWebhookPayload

Body of `banklink.completed`, sent once per completed bank link with every bank account found under it.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**bank_link_id** | **str** | The id of the completed bank link, as given when it was created (not always a UUID). | 
**bank_accounts** | [**List[BankLinkCompletedWebhookPayloadBankAccount]**](BankLinkCompletedWebhookPayloadBankAccount.md) |  | 

## Example

```python
from astrada.models.bank_link_completed_webhook_payload import BankLinkCompletedWebhookPayload

body = {'bankAccounts': [{'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                          'cards': [{'enrollmentType': 'bank-feed',
                                     'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                     'last4digits': 'standin',
                                     'network': 'standin',
                                     'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
                          'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                          'mask': 'standin',
                          'name': 'standin',
                          'type': 'standin'}],
        'bankLinkId': 'standin'}
# Read a BankLinkCompletedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
bank_link_completed_webhook_payload = BankLinkCompletedWebhookPayload.from_dict(body)
assert bank_link_completed_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_completed_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


