# PageLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**next** | [**Link**](Link.md) |  | [optional] 

## Example

```python
from astrada.models.page_links import PageLinks

body = {'next': {'deprecation': 'standin',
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
# Read a PageLinks from a JSON body as the API sends it (the dict json.loads gives).
page_links = PageLinks.from_dict(body)
assert page_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(page_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


