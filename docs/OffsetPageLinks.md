# OffsetPageLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**first** | [**Link**](Link.md) |  | [optional] 
**next** | [**Link**](Link.md) |  | [optional] 
**prev** | [**Link**](Link.md) |  | [optional] 
**last** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.models.offset_page_links import OffsetPageLinks

body = {'first': {'deprecation': 'standin',
                  'href': 'standin',
                  'hreflang': 'standin',
                  'name': 'standin',
                  'profile': 'standin',
                  'templated': True,
                  'title': 'standin',
                  'type': 'standin'},
        'last': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'next': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'prev': {'deprecation': 'standin',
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
# Read a OffsetPageLinks from a JSON body as the API sends it (the dict json.loads gives).
offset_page_links = OffsetPageLinks.from_dict(body)
assert offset_page_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(offset_page_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


