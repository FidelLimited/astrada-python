# Problem

An error body in the problem details format (`application/problem+json`). Every error response without its own fields uses it. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**type** | **str** |  | [optional] 
**instance** | **str** |  | [optional] 
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 
**detail** | **str** |  | 
**title** | **str** | A short summary of the status, for example &#x60;Unauthorized&#x60;, &#x60;Forbidden&#x60;, &#x60;Not Found&#x60; or &#x60;Internal Server Error&#x60;. Each response&#39;s example shows its value.  | 

## Example

```python
from astrada.sandbox.models.problem import Problem

body = {'detail': 'standin', 'instance': 'standin', 'status': 1, 'title': 'standin', 'type': 'standin'}
# Read a Problem from a JSON body as the API sends it (the dict json.loads gives).
problem = Problem.from_dict(body)
assert problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


