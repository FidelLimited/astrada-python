# Link


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**href** | **str** |  | 
**templated** | **bool** |  | [optional] 
**type** | **str** |  | [optional] 
**deprecation** | **str** |  | [optional] 
**name** | **str** |  | [optional] 
**profile** | **str** |  | [optional] 
**title** | **str** |  | [optional] 
**hreflang** | **str** |  | [optional] 

## Example

```python
from astrada.banking.models.link import Link

body = {'deprecation': 'standin',
        'href': 'standin',
        'hreflang': 'standin',
        'name': 'standin',
        'profile': 'standin',
        'templated': True,
        'title': 'standin',
        'type': 'standin'}
# Read a Link from a JSON body as the API sends it (the dict json.loads gives).
link = Link.from_dict(body)
assert link is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(link.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


