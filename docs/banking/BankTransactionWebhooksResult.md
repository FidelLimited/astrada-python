# BankTransactionWebhooksResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**message** | **str** | Human-readable summary of the operation. | 
**emitted** | **int** | Number of webhook events emitted. | 
**resent** | **int** | Number of webhooks resent. | 
**matched** | **int** | Number of transactions that were matched. | 
**skipped** | **int** | Number of transactions that were skipped. | 
**failed** | [**List[BankTransactionWebhookFailure]**](BankTransactionWebhookFailure.md) | Transactions that failed to process. | 
**dispatched** | **int** | Number of standalone bank-only emissions dispatched for still-unmatched transactions. Only present when &#x60;dispatchUnmatched&#x60; was requested (and on service versions that support the flag). | [optional] 
**dispatch_error** | **str** | Present when the standalone dispatch step failed after a successful re-match; the matching results above still stand. | [optional] 

## Example

```python
from astrada.banking.models.bank_transaction_webhooks_result import BankTransactionWebhooksResult

body = {'dispatchError': 'standin',
        'dispatched': 1,
        'emitted': 1,
        'failed': [{'error': 'standin', 'id': 'standin'}],
        'matched': 1,
        'message': 'standin',
        'resent': 1,
        'skipped': 1}
# Read a BankTransactionWebhooksResult from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_webhooks_result = BankTransactionWebhooksResult.from_dict(body)
assert bank_transaction_webhooks_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_webhooks_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


