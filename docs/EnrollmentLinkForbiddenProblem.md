# EnrollmentLinkForbiddenProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**code** | **str** |  | [optional] 

## Example

```python
from astrada.models.enrollment_link_forbidden_problem import EnrollmentLinkForbiddenProblem

body = {'code': 'LINK_SESSION_FORBIDDEN', 'detail': 'standin', 'title': 'Forbidden'}
# Read a EnrollmentLinkForbiddenProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_forbidden_problem = EnrollmentLinkForbiddenProblem.from_dict(body)
assert enrollment_link_forbidden_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_forbidden_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


