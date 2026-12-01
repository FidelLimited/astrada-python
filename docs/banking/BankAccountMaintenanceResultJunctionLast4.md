# BankAccountMaintenanceResultJunctionLast4

Present only when `backfillJunctionLast4: true` was sent.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**rows_updated** | **int** | Links that gained a last 4 in this run. | 
**rows_unresolved** | **int** | Links still without one (the directory did not list the card). | 
**directory_unavailable** | **bool** | True when this action&#39;s own read of the cards directory failed (the mask pass does not fail on it); call again later. | 

## Example

```python
from astrada.banking.models.bank_account_maintenance_result_junction_last4 import BankAccountMaintenanceResultJunctionLast4

body = {'directoryUnavailable': True, 'rowsUnresolved': 1, 'rowsUpdated': 1}
# Read a BankAccountMaintenanceResultJunctionLast4 from a JSON body as the API sends it (the dict json.loads gives).
bank_account_maintenance_result_junction_last4 = BankAccountMaintenanceResultJunctionLast4.from_dict(body)
assert bank_account_maintenance_result_junction_last4 is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_maintenance_result_junction_last4.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


