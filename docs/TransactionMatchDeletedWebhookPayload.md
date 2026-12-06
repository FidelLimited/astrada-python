# TransactionMatchDeletedWebhookPayload

Body of `transaction.match.deleted`, sent when a match announced by `transaction.match.created` is removed.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**match_id** | **str** |  | 
**bank_transaction_id** | **str** |  | 
**card_transaction_id** | **str** |  | 
**reason** | **str** (`astrada.TransactionMatchDeletedReason`) |  | 

## Example

```python
from astrada.models.transaction_match_deleted_webhook_payload import TransactionMatchDeletedWebhookPayload

body = {'bankTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'cardTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'matchId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'reason': 'bank_transaction_retired'}
# Read a TransactionMatchDeletedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_deleted_webhook_payload = TransactionMatchDeletedWebhookPayload.from_dict(body)
assert transaction_match_deleted_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_deleted_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


