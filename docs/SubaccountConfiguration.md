# SubaccountConfiguration

Subaccount network and regional configurations which determine the available networks and geographies during card enrollment.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**visa** | [**SubaccountConfigurationVISA**](SubaccountConfigurationVISA.md) |  | [optional] 
**mastercard** | [**SubaccountConfigurationMASTERCARD**](SubaccountConfigurationMASTERCARD.md) |  | [optional] 
**amex** | [**SubaccountConfigurationAMEX**](SubaccountConfigurationAMEX.md) |  | [optional] 

## Example

```python
from astrada.models.subaccount_configuration import SubaccountConfiguration

body = {'AMEX': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                     'blockedFundingCardTypes': ['DEBIT'],
                                     'countries': ['USA']},
                 'countries': ['USA'],
                 'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                       'blockedFundingCardTypes': ['DEBIT'],
                                       'countries': ['USA']}},
        'MASTERCARD': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                           'blockedFundingCardTypes': ['DEBIT'],
                                           'countries': ['USA']},
                       'countries': ['USA'],
                       'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                             'blockedFundingCardTypes': ['DEBIT'],
                                             'countries': ['USA']}},
        'VISA': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                     'blockedFundingCardTypes': ['DEBIT'],
                                     'countries': ['USA']},
                 'countries': ['USA'],
                 'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                       'blockedFundingCardTypes': ['DEBIT'],
                                       'countries': ['USA']}}}
# Read a SubaccountConfiguration from a JSON body as the API sends it (the dict json.loads gives).
subaccount_configuration = SubaccountConfiguration.from_dict(body)
assert subaccount_configuration is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_configuration.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


