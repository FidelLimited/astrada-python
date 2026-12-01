# BankAccountTransactionsRefreshResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank account identifier. | 
**requested_at** | **datetime** | When the check was requested. | 
**duration_ms** | **int** | How long the provider took to run the check. | 

## Example

```python
from astrada.banking.models.bank_account_transactions_refresh_result import BankAccountTransactionsRefreshResult

body = {'durationMs': 1,
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'requestedAt': '2026-01-15T10:00:00Z'}
# Read a BankAccountTransactionsRefreshResult from a JSON body as the API sends it (the dict json.loads gives).
bank_account_transactions_refresh_result = BankAccountTransactionsRefreshResult.from_dict(body)
assert bank_account_transactions_refresh_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_transactions_refresh_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


