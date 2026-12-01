# RawTransactionMessage


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**RawTransactionMessageLinks**](RawTransactionMessageLinks.md) |  | 
**raw** | **object** | The raw payload from the network that originated the underlying transaction message (will vary by network and message). | 

## Example

```python
from astrada.models.raw_transaction_message import RawTransactionMessage

body = {'_links': {'message': {'deprecation': 'standin',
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
                            'type': 'standin'}},
        'raw': {}}
# Read a RawTransactionMessage from a JSON body as the API sends it (the dict json.loads gives).
raw_transaction_message = RawTransactionMessage.from_dict(body)
assert raw_transaction_message is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(raw_transaction_message.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


