# UnprocessableEntity


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**detail** | **str** |  | 
**title** | **str** |  | 
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 

## Example

```python
from astrada.sandbox.models.unprocessable_entity import UnprocessableEntity

body = {'detail': 'standin', 'status': 1, 'title': 'Unprocessable Entity'}
# Read a UnprocessableEntity from a JSON body as the API sends it (the dict json.loads gives).
unprocessable_entity = UnprocessableEntity.from_dict(body)
assert unprocessable_entity is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(unprocessable_entity.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


