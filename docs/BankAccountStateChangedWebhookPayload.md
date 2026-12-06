# BankAccountStateChangedWebhookPayload

Body of `bankaccount.state_changed`, sent when a bank account's connection state changes.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**bank_account_id** | **str** | The bank account whose state changed. | 
**state** | **str** (`astrada.BankAccountState`) | The new state. | 
**previous_state** | **str** | The state before the change, as stored on the bank account. | 
**reason** | **str** | Why the state changed, such as &#x60;consent_expiring&#x60;. New values may be added. &#x60;null&#x60; when no reason applies. | 
**expires_at** | **datetime** | When the bank consent expires, when known; &#x60;null&#x60; otherwise. | 

## Example

```python
from astrada.models.bank_account_state_changed_webhook_payload import BankAccountStateChangedWebhookPayload

body = {'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'expiresAt': '2026-01-15T10:00:00Z',
        'previousState': 'standin',
        'reason': 'standin',
        'state': 'active'}
# Read a BankAccountStateChangedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
bank_account_state_changed_webhook_payload = BankAccountStateChangedWebhookPayload.from_dict(body)
assert bank_account_state_changed_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_state_changed_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


