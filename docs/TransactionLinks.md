# TransactionLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**messages** | [**List[Link]**](Link.md) |  | 
**card** | [**Link**](Link.md) |  | [optional] 
**var_self** | [**Link**](Link.md) |  | [optional] 
**subaccount** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.models.transaction_links import TransactionLinks

body = {'card': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'messages': [{'deprecation': 'standin',
                      'href': 'standin',
                      'hreflang': 'standin',
                      'name': 'standin',
                      'profile': 'standin',
                      'templated': True,
                      'title': 'standin',
                      'type': 'standin'}],
        'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'subaccount': {'deprecation': 'standin',
                       'href': 'standin',
                       'hreflang': 'standin',
                       'name': 'standin',
                       'profile': 'standin',
                       'templated': True,
                       'title': 'standin',
                       'type': 'standin'}}
# Read a TransactionLinks from a JSON body as the API sends it (the dict json.loads gives).
transaction_links = TransactionLinks.from_dict(body)
assert transaction_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


