# SubaccountCreateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** | The name of the subaccount | 
**configurations** | [**CreateSubaccountConfigurations**](CreateSubaccountConfigurations.md) |  | 
**merchant_enrichment_enabled** | **bool** | Turn merchant enrichment on or off for this subaccount. Turning it on works only when Astrada has turned it on for your account (on request); otherwise the request is refused. Turning it off always works. Leave it out to take the account&#39;s value.  | [optional] 

## Example

```python
from astrada.models.subaccount_create_params import SubaccountCreateParams

body = {'configurations': {'AMEX': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                        'blockedFundingCardTypes': ['DEBIT']},
                                    'countries': ['USA'],
                                    'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                          'blockedFundingCardTypes': ['DEBIT']}},
                           'MASTERCARD': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                              'blockedFundingCardTypes': ['DEBIT']},
                                          'countries': ['USA'],
                                          'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                'blockedFundingCardTypes': ['DEBIT']}},
                           'VISA': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                        'blockedFundingCardTypes': ['DEBIT']},
                                    'countries': ['USA'],
                                    'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                          'blockedFundingCardTypes': ['DEBIT']}}},
        'merchantEnrichmentEnabled': True,
        'name': 'standin'}
# Read a SubaccountCreateParams from a JSON body as the API sends it (the dict json.loads gives).
subaccount_create_params = SubaccountCreateParams.from_dict(body)
assert subaccount_create_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_create_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


