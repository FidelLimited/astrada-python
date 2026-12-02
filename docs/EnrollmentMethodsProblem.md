# EnrollmentMethodsProblem

A `400 Bad Request` body from `POST /enrollment-methods`: a validation problem, or a problem with `errorCode` `card_subscription.card_network_not_supported` when the BIN's card network is not supported. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**status** | **int** | The HTTP status code of the response, repeated in the body. | [optional] 
**detail** | **str** |  | 
**title** | **str** |  | 
**errors** | [**List[ValidationProblemItem]**](ValidationProblemItem.md) |  | [optional] 
**type** | **str** |  | 
**error_code** | **str** |  | 

## Example

```python
from astrada.models.enrollment_methods_problem import EnrollmentMethodsProblem

body = {'detail': 'standin',
        'errors': [{'detail': 'standin', 'instance': 'standin', 'title': 'standin'}],
        'status': 1,
        'title': 'standin'}
# Read a EnrollmentMethodsProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_methods_problem = EnrollmentMethodsProblem.from_dict(body)
assert enrollment_methods_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_methods_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


