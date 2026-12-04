# IdempotentCreateValidationProblem

A `400 Bad Request` body from a create that takes an `Idempotency-Key`. `errors`, when present, lists each problem found in the request. `code` `IDEMPOTENCY_KEY_INVALID` means the `Idempotency-Key` header is not a valid key, and nothing was run. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 
**detail** | **str** |  | 
**title** | **str** | A short summary of the status, &#x60;Bad Request&#x60; on this response. | 
**code** | **str** |  | [optional] 
**errors** | [**List[ValidationProblemItem]**](ValidationProblemItem.md) |  | [optional] 

## Example

```python
from astrada.models.idempotent_create_validation_problem import IdempotentCreateValidationProblem

body = {'code': 'IDEMPOTENCY_KEY_INVALID',
        'detail': 'standin',
        'errors': [{'detail': 'standin', 'instance': 'standin', 'title': 'standin'}],
        'status': 1,
        'title': 'standin'}
# Read a IdempotentCreateValidationProblem from a JSON body as the API sends it (the dict json.loads gives).
idempotent_create_validation_problem = IdempotentCreateValidationProblem.from_dict(body)
assert idempotent_create_validation_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(idempotent_create_validation_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


