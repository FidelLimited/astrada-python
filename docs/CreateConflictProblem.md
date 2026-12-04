# CreateConflictProblem

A `409` from a create that takes an `Idempotency-Key`. Without `code`, the object already exists, and `currentValue` (when present) is its id. With `code` `IDEMPOTENCY_KEY_IN_FLIGHT`, a request with the same `Idempotency-Key` is still running; send it again after a second or two. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | [optional] 
**detail** | **str** |  | 
**current_value** | **str** | The id of the object that already exists. | [optional] 
**code** | **str** |  | [optional] 

## Example

```python
from astrada.models.create_conflict_problem import CreateConflictProblem

body = {'code': 'IDEMPOTENCY_KEY_IN_FLIGHT',
        'currentValue': 'standin',
        'detail': 'standin',
        'title': 'Conflict'}
# Read a CreateConflictProblem from a JSON body as the API sends it (the dict json.loads gives).
create_conflict_problem = CreateConflictProblem.from_dict(body)
assert create_conflict_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(create_conflict_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


