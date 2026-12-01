# ValidationProblem

A `400 Bad Request` body. `errors`, when present, lists each problem found in the request. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 
**detail** | **str** |  | 
**title** | **str** | A short summary of the status, &#x60;Bad Request&#x60; on this response. | 
**errors** | [**List[ValidationProblemItem]**](ValidationProblemItem.md) |  | [optional] 

## Example

```python
from astrada.sandbox.models.validation_problem import ValidationProblem

body = {'detail': 'standin',
        'errors': [{'detail': 'standin', 'instance': 'standin', 'title': 'standin'}],
        'status': 1,
        'title': 'standin'}
# Read a ValidationProblem from a JSON body as the API sends it (the dict json.loads gives).
validation_problem = ValidationProblem.from_dict(body)
assert validation_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(validation_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


