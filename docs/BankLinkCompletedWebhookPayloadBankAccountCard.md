# BankLinkCompletedWebhookPayloadBankAccountCard


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The new card&#39;s id. | 
**subscription_id** | **str** | The new card&#39;s subscription. | 
**last4digits** | **str** |  | 
**network** | **str** | The card network, such as &#x60;amex&#x60;. | 
**enrollment_type** | **str** |  | 

## Example

```python
from astrada.models.bank_link_completed_webhook_payload_bank_account_card import BankLinkCompletedWebhookPayloadBankAccountCard

body = {'enrollmentType': 'bank-feed',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'last4digits': 'standin',
        'network': 'standin',
        'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankLinkCompletedWebhookPayloadBankAccountCard from a JSON body as the API sends it (the dict json.loads gives).
bank_link_completed_webhook_payload_bank_account_card = BankLinkCompletedWebhookPayloadBankAccountCard.from_dict(body)
assert bank_link_completed_webhook_payload_bank_account_card is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_completed_webhook_payload_bank_account_card.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


