# BankAccountMaintenanceParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**subaccount_id** | **str** | The subaccount to run maintenance over. | 
**mint** | **bool** | After the mask pass, also mint a bank-feed card for each of the subaccount&#39;s eligible credit bank accounts that holds no card. Accounts that already hold a minted card are skipped.  | [optional] [default to False]
**backfill_junction_last4** | **bool** | After the mask pass, also fill each of the subaccount&#39;s card links with the last 4 it answers to, where still unknown, from the cards directory.  | [optional] [default to False]
**create_cardholder_cards** | **bool** | After the mask pass, also create and name the bank-feed cards of the cardholders behind the subaccount&#39;s pooled American Express billing accounts, as the scheduled job does. Does nothing unless Astrada has switched the feature on for the subaccount.  | [optional] [default to False]

## Example

```python
from astrada.banking.models.bank_account_maintenance_params import BankAccountMaintenanceParams

body = {'backfillJunctionLast4': True,
        'createCardholderCards': True,
        'mint': True,
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankAccountMaintenanceParams from a JSON body as the API sends it (the dict json.loads gives).
bank_account_maintenance_params = BankAccountMaintenanceParams.from_dict(body)
assert bank_account_maintenance_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_maintenance_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


