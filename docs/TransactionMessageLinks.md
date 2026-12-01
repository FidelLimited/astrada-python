# TransactionMessageLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**raw** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.models.transaction_message_links import TransactionMessageLinks

body = {'raw': {'deprecation': 'standin',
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
# Read a TransactionMessageLinks from a JSON body as the API sends it (the dict json.loads gives).
transaction_message_links = TransactionMessageLinks.from_dict(body)
assert transaction_message_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_message_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


