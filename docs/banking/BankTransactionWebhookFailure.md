# BankTransactionWebhookFailure

A transaction that failed to process, with why.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The transaction identifier that failed. | [optional] 
**error** | **str** | The error message describing why processing failed. | [optional] 

## Example

```python
from astrada.banking.models.bank_transaction_webhook_failure import BankTransactionWebhookFailure

body = {'error': 'standin', 'id': 'standin'}
# Read a BankTransactionWebhookFailure from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_webhook_failure = BankTransactionWebhookFailure.from_dict(body)
assert bank_transaction_webhook_failure is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_webhook_failure.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


