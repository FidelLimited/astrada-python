# BankTransactionLinks

HAL-style links to related resources.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**bank_account** | [**Link**](Link.md) |  | 
**card** | [**Link**](Link.md) |  | [optional] 
**match** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.banking.models.bank_transaction_links import BankTransactionLinks

body = {'bankAccount': {'deprecation': 'standin',
                        'href': 'standin',
                        'hreflang': 'standin',
                        'name': 'standin',
                        'profile': 'standin',
                        'templated': True,
                        'title': 'standin',
                        'type': 'standin'},
        'card': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'match': {'deprecation': 'standin',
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
                 'type': 'standin'}}
# Read a BankTransactionLinks from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_links = BankTransactionLinks.from_dict(body)
assert bank_transaction_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


