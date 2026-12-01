# CreateSubaccountConfigurationsVISA


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**countries** | [**VisaCountriesOrWildcard**](VisaCountriesOrWildcard.md) |  | 
**single_enrollment** | [**CreateSubaccountConfigurationsVISASingleEnrollment**](CreateSubaccountConfigurationsVISASingleEnrollment.md) |  | [optional] 
**bulk_enrollment** | [**CreateSubaccountConfigurationsVISABulkEnrollment**](CreateSubaccountConfigurationsVISABulkEnrollment.md) |  | [optional] 

## Example

```python
from astrada.models.create_subaccount_configurations_visa import CreateSubaccountConfigurationsVISA

body = {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']},
        'countries': ['USA'],
        'single-enrollment': {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']}}
# Read a CreateSubaccountConfigurationsVISA from a JSON body as the API sends it (the dict json.loads gives).
create_subaccount_configurations_visa = CreateSubaccountConfigurationsVISA.from_dict(body)
assert create_subaccount_configurations_visa is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(create_subaccount_configurations_visa.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


