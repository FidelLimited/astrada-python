# BankTransactionDeletedWebhookPayload

Body of `banktransaction.deleted`, sent when a bank transaction announced by `banktransaction.created` is removed.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank transaction id, as in &#x60;banktransaction.created&#x60;. | 
**bank_account_id** | **str** | The bank account the transaction belonged to. | [optional] 
**deleted_at** | **datetime** | When the deletion was sent. | 
**reason** | **str** (`astrada.BankTransactionDeletedReason`) |  | 

## Example

```python
from astrada.models.bank_transaction_deleted_webhook_payload import BankTransactionDeletedWebhookPayload

body = {'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'deletedAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'reason': 'provider_removed'}
# Read a BankTransactionDeletedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_deleted_webhook_payload = BankTransactionDeletedWebhookPayload.from_dict(body)
assert bank_transaction_deleted_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_deleted_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


