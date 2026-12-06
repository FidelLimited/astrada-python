# BankLinkCompletedWebhookPayloadBankAccount


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank account id. | 
**name** | **str** | The account name from the bank. | 
**mask** | **str** | The last digits of the account number; for a &#x60;credit&#x60; account, the card&#39;s last 4. | 
**type** | **str** | The normalized account type, such as &#x60;credit&#x60;. | 
**card_ids** | **List[str]** | Every card linked to the account at completion. Empty when there is none. | 
**cards** | [**List[BankLinkCompletedWebhookPayloadBankAccountCard]**](BankLinkCompletedWebhookPayloadBankAccountCard.md) | The &#x60;bank-feed&#x60; cards created from the account at completion. Absent when none was created. | [optional] 

## Example

```python
from astrada.models.bank_link_completed_webhook_payload_bank_account import BankLinkCompletedWebhookPayloadBankAccount

body = {'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
        'cards': [{'enrollmentType': 'bank-feed',
                   'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'last4digits': 'standin',
                   'network': 'standin',
                   'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'mask': 'standin',
        'name': 'standin',
        'type': 'standin'}
# Read a BankLinkCompletedWebhookPayloadBankAccount from a JSON body as the API sends it (the dict json.loads gives).
bank_link_completed_webhook_payload_bank_account = BankLinkCompletedWebhookPayloadBankAccount.from_dict(body)
assert bank_link_completed_webhook_payload_bank_account is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_completed_webhook_payload_bank_account.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


