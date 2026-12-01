# BankAccountMaintenanceResultMintedValue


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_id** | **str** |  | 
**subscription_id** | **str** |  | 
**linked_here** | **bool** |  | 

## Example

```python
from astrada.banking.models.bank_account_maintenance_result_minted_value import BankAccountMaintenanceResultMintedValue

body = {'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'linkedHere': True,
        'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankAccountMaintenanceResultMintedValue from a JSON body as the API sends it (the dict json.loads gives).
bank_account_maintenance_result_minted_value = BankAccountMaintenanceResultMintedValue.from_dict(body)
assert bank_account_maintenance_result_minted_value is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_maintenance_result_minted_value.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


