# UnprocessableEntity


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**detail** | **str** |  | 
**title** | **str** |  | 

## Example

```python
from astrada.models.unprocessable_entity import UnprocessableEntity

body = {'detail': 'standin', 'title': 'Unprocessable Entity'}
# Read a UnprocessableEntity from a JSON body as the API sends it (the dict json.loads gives).
unprocessable_entity = UnprocessableEntity.from_dict(body)
assert unprocessable_entity is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(unprocessable_entity.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


