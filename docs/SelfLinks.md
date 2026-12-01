# SelfLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 

## Example

```python
from astrada.models.self_links import SelfLinks

body = {'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'}}
# Read a SelfLinks from a JSON body as the API sends it (the dict json.loads gives).
self_links = SelfLinks.from_dict(body)
assert self_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(self_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


