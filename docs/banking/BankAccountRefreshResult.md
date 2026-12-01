# BankAccountRefreshResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank account identifier. | 
**hosted_link** | **str** | A hosted URL for the user to complete re-authentication. | 
**expires_at** | **datetime** | When the hosted link expires. | 

## Example

```python
from astrada.banking.models.bank_account_refresh_result import BankAccountRefreshResult

body = {'expiresAt': '2026-01-15T10:00:00Z',
        'hostedLink': 'standin',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankAccountRefreshResult from a JSON body as the API sends it (the dict json.loads gives).
bank_account_refresh_result = BankAccountRefreshResult.from_dict(body)
assert bank_account_refresh_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_refresh_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


