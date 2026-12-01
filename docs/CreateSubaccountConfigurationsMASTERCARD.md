# CreateSubaccountConfigurationsMASTERCARD


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**countries** | [**MastercardCountriesOrWildcard**](MastercardCountriesOrWildcard.md) |  | 
**single_enrollment** | [**CreateSubaccountConfigurationsMASTERCARDSingleEnrollment**](CreateSubaccountConfigurationsMASTERCARDSingleEnrollment.md) |  | [optional] 
**bulk_enrollment** | [**CreateSubaccountConfigurationsMASTERCARDBulkEnrollment**](CreateSubaccountConfigurationsMASTERCARDBulkEnrollment.md) |  | [optional] 

## Example

```python
from astrada.models.create_subaccount_configurations_mastercard import CreateSubaccountConfigurationsMASTERCARD

body = {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']},
        'countries': ['USA'],
        'single-enrollment': {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']}}
# Read a CreateSubaccountConfigurationsMASTERCARD from a JSON body as the API sends it (the dict json.loads gives).
create_subaccount_configurations_mastercard = CreateSubaccountConfigurationsMASTERCARD.from_dict(body)
assert create_subaccount_configurations_mastercard is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(create_subaccount_configurations_mastercard.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


