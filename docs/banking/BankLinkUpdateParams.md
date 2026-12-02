# BankLinkUpdateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**state** | **str** (`astrada.BankLinkState`) | The target state for the bank link. Only &#x60;completed&#x60; is accepted. | 
**consent** | [**BankLinkConsent**](BankLinkConsent.md) |  | [optional] 

## Example

```python
from astrada.banking.models.bank_link_update_params import BankLinkUpdateParams

body = {'consent': {'channel': 'sdk-unified',
                    'customerTermsHash': 'x',
                    'customerTermsVersionId': 'x',
                    'sdkVersion': 'x',
                    'textHash': 'x',
                    'textVersionId': 'x',
                    'variables': {}},
        'state': 'completed'}
# Read a BankLinkUpdateParams from a JSON body as the API sends it (the dict json.loads gives).
bank_link_update_params = BankLinkUpdateParams.from_dict(body)
assert bank_link_update_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_update_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


