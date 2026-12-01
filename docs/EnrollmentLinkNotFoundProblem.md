# EnrollmentLinkNotFoundProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**code** | **str** |  | 

## Example

```python
from astrada.models.enrollment_link_not_found_problem import EnrollmentLinkNotFoundProblem

body = {'code': 'ENROLLMENT_LINK_NOT_FOUND', 'detail': 'standin', 'title': 'Not Found'}
# Read a EnrollmentLinkNotFoundProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_not_found_problem = EnrollmentLinkNotFoundProblem.from_dict(body)
assert enrollment_link_not_found_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_not_found_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


