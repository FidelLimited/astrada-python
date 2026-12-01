# BankAccountLinks

HAL-style links to related resources.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**transactions** | [**Link**](Link.md) |  | 
**bank_link** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.banking.models.bank_account_links import BankAccountLinks

body = {'bankLink': {'deprecation': 'standin',
                     'href': 'standin',
                     'hreflang': 'standin',
                     'name': 'standin',
                     'profile': 'standin',
                     'templated': True,
                     'title': 'standin',
                     'type': 'standin'},
        'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'transactions': {'deprecation': 'standin',
                         'href': 'standin',
                         'hreflang': 'standin',
                         'name': 'standin',
                         'profile': 'standin',
                         'templated': True,
                         'title': 'standin',
                         'type': 'standin'}}
# Read a BankAccountLinks from a JSON body as the API sends it (the dict json.loads gives).
bank_account_links = BankAccountLinks.from_dict(body)
assert bank_account_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


