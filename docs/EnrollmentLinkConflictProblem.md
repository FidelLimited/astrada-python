# EnrollmentLinkConflictProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**code** | **str** (`astrada.EnrollmentLinkConflictCode`) |  | 

## Example

```python
from astrada.models.enrollment_link_conflict_problem import EnrollmentLinkConflictProblem

body = {'code': 'ENROLLMENT_LINKS_NOT_ENABLED', 'detail': 'standin', 'title': 'Conflict'}
# Read a EnrollmentLinkConflictProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_conflict_problem = EnrollmentLinkConflictProblem.from_dict(body)
assert enrollment_link_conflict_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_conflict_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


