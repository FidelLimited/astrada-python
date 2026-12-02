# SubaccountConfigurationVISA


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**countries** | **List[str]** | List of contracted regional areas for Visa | [deprecated list of values: The API takes any value here now; this enum keeps the values the SDK released, until the next major version.]
**single_enrollment** | [**SubaccountConfigurationVISASingleEnrollment**](SubaccountConfigurationVISASingleEnrollment.md) |  | 
**bulk_enrollment** | [**SubaccountConfigurationVISABulkEnrollment**](SubaccountConfigurationVISABulkEnrollment.md) |  | 

## Example

```python
from astrada.models.subaccount_configuration_visa import SubaccountConfigurationVISA

body = {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                            'blockedFundingCardTypes': ['DEBIT'],
                            'countries': ['GBR']},
        'countries': ['GBR'],
        'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                              'blockedFundingCardTypes': ['DEBIT'],
                              'countries': ['GBR']}}
# Read a SubaccountConfigurationVISA from a JSON body as the API sends it (the dict json.loads gives).
subaccount_configuration_visa = SubaccountConfigurationVISA.from_dict(body)
assert subaccount_configuration_visa is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_configuration_visa.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


