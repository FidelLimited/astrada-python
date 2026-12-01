# TransactionMatchLinks

HAL-style links to related resources.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**card_transaction** | [**Link**](Link.md) |  | 
**bank_transaction** | [**Link**](Link.md) |  | 
**card** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.banking.models.transaction_match_links import TransactionMatchLinks

body = {'bankTransaction': {'deprecation': 'standin',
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
        'cardTransaction': {'deprecation': 'standin',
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
# Read a TransactionMatchLinks from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_links = TransactionMatchLinks.from_dict(body)
assert transaction_match_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


