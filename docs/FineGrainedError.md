# FineGrainedError


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**detail** | **str** |  | 
**title** | **str** |  | 
**type** | **str** |  | 
**error_code** | **str** |  | 

## Example

```python
from astrada.models.fine_grained_error import FineGrainedError

body = {'detail': 'standin', 'errorCode': 'standin', 'title': 'standin', 'type': 'standin'}
# Read a FineGrainedError from a JSON body as the API sends it (the dict json.loads gives).
fine_grained_error = FineGrainedError.from_dict(body)
assert fine_grained_error is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(fine_grained_error.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


