# Conflict


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**detail** | **str** |  | 
**title** | **str** |  | [optional] 
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 
**current_value** | **str** | Current value for the property causing the conflict | [optional] 
**requested_value** | **str** | Requested value for the property causing the conflict | [optional] 

## Example

```python
from astrada.sandbox.models.conflict import Conflict

body = {'currentValue': 'standin',
        'detail': 'standin',
        'requestedValue': 'standin',
        'status': 1,
        'title': 'Conflict'}
# Read a Conflict from a JSON body as the API sends it (the dict json.loads gives).
conflict = Conflict.from_dict(body)
assert conflict is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(conflict.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


