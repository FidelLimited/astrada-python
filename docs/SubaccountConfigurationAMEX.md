# SubaccountConfigurationAMEX


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**countries** | **List[str]** | List of contracted regional areas for American Express | [deprecated list of values: The API takes any value here now; this enum keeps the values the SDK released, until the next major version.]
**single_enrollment** | [**SubaccountConfigurationAMEXSingleEnrollment**](SubaccountConfigurationAMEXSingleEnrollment.md) |  | 
**bulk_enrollment** | [**SubaccountConfigurationAMEXBulkEnrollment**](SubaccountConfigurationAMEXBulkEnrollment.md) |  | 

## Example

```python
from astrada.models.subaccount_configuration_amex import SubaccountConfigurationAMEX

body = {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                            'blockedFundingCardTypes': ['DEBIT'],
                            'countries': ['GBR']},
        'countries': ['GBR'],
        'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                              'blockedFundingCardTypes': ['DEBIT'],
                              'countries': ['GBR']}}
# Read a SubaccountConfigurationAMEX from a JSON body as the API sends it (the dict json.loads gives).
subaccount_configuration_amex = SubaccountConfigurationAMEX.from_dict(body)
assert subaccount_configuration_amex is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_configuration_amex.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


