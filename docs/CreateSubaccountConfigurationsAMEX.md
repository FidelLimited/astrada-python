# CreateSubaccountConfigurationsAMEX


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**countries** | [**AmexCountriesOrWildcard**](AmexCountriesOrWildcard.md) |  | 
**single_enrollment** | [**CreateSubaccountConfigurationsAMEXSingleEnrollment**](CreateSubaccountConfigurationsAMEXSingleEnrollment.md) |  | [optional] 
**bulk_enrollment** | [**CreateSubaccountConfigurationsAMEXBulkEnrollment**](CreateSubaccountConfigurationsAMEXBulkEnrollment.md) |  | [optional] 

## Example

```python
from astrada.models.create_subaccount_configurations_amex import CreateSubaccountConfigurationsAMEX

body = {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']},
        'countries': ['USA'],
        'single-enrollment': {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']}}
# Read a CreateSubaccountConfigurationsAMEX from a JSON body as the API sends it (the dict json.loads gives).
create_subaccount_configurations_amex = CreateSubaccountConfigurationsAMEX.from_dict(body)
assert create_subaccount_configurations_amex is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(create_subaccount_configurations_amex.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


