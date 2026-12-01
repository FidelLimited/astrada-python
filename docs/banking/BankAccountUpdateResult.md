# BankAccountUpdateResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank account identifier. | 
**card_ids** | **List[str]** | The linked card identifiers. | 
**state** | **str** | The current state of the bank account. | 
**updated_at** | **datetime** | When the bank account was last updated. | 
**backfill** | [**BankAccountUpdateResultBackfill**](BankAccountUpdateResultBackfill.md) |  | [optional] 

## Example

```python
from astrada.banking.models.bank_account_update_result import BankAccountUpdateResult

body = {'backfill': {'matchesFound': 1, 'transactionsProcessed': 1},
        'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'state': 'standin',
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a BankAccountUpdateResult from a JSON body as the API sends it (the dict json.loads gives).
bank_account_update_result = BankAccountUpdateResult.from_dict(body)
assert bank_account_update_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_update_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


