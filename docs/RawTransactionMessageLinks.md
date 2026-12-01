# RawTransactionMessageLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**message** | [**Link**](Link.md) |  | 

## Example

```python
from astrada.models.raw_transaction_message_links import RawTransactionMessageLinks

body = {'message': {'deprecation': 'standin',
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
# Read a RawTransactionMessageLinks from a JSON body as the API sends it (the dict json.loads gives).
raw_transaction_message_links = RawTransactionMessageLinks.from_dict(body)
assert raw_transaction_message_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(raw_transaction_message_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


