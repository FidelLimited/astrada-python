# IdempotencyProblem

An `Idempotency-Key` error. `code` says which:  - `IDEMPOTENCY_KEY_IN_FLIGHT` (`409`): a request with this key is still running. Send the   same request again after a second or two; once the first one finishes, you get its   response. - `IDEMPOTENCY_KEY_INVALID` (`400`): the header is empty, longer than 255 characters, or   holds a space or a character outside printable ASCII. Nothing was run. - `IDEMPOTENCY_KEY_REUSED` (`422`): this key was already used, within the last 24 hours,   for a request with a different body. Nothing was created. Use a new key for a new create. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 
**code** | **str** (`astrada.IdempotencyProblemCode`) |  | 

## Example

```python
from astrada.models.idempotency_problem import IdempotencyProblem

body = {'code': 'IDEMPOTENCY_KEY_INVALID', 'detail': 'standin', 'status': 1, 'title': 'standin'}
# Read a IdempotencyProblem from a JSON body as the API sends it (the dict json.loads gives).
idempotency_problem = IdempotencyProblem.from_dict(body)
assert idempotency_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(idempotency_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


