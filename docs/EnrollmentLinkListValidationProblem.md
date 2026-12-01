# EnrollmentLinkListValidationProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**code** | **str** |  | [optional] 
**errors** | [**List[ValidationProblemItem]**](ValidationProblemItem.md) |  | [optional] 

## Example

```python
from astrada.models.enrollment_link_list_validation_problem import EnrollmentLinkListValidationProblem

body = {'code': 'INVALID_CURSOR',
        'detail': 'standin',
        'errors': [{'detail': 'standin', 'instance': 'standin', 'title': 'standin'}],
        'title': 'Bad Request'}
# Read a EnrollmentLinkListValidationProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_list_validation_problem = EnrollmentLinkListValidationProblem.from_dict(body)
assert enrollment_link_list_validation_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_list_validation_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


