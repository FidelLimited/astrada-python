# BankAccountBackfillResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank account identifier. | 
**transactions_processed** | **int** | Unmatched bank transactions in the window that matching looked at, whether imported by this call or already stored. | 
**matches_found** | **int** | Matches found against the account&#39;s linked cards during the backfill. | 

## Example

```python
from astrada.banking.models.bank_account_backfill_result import BankAccountBackfillResult

body = {'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b', 'matchesFound': 1, 'transactionsProcessed': 1}
# Read a BankAccountBackfillResult from a JSON body as the API sends it (the dict json.loads gives).
bank_account_backfill_result = BankAccountBackfillResult.from_dict(body)
assert bank_account_backfill_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_backfill_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


