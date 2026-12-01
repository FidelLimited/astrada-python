# EnrollmentLinkSubaccountNotFoundProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**code** | **str** |  | 

## Example

```python
from astrada.models.enrollment_link_subaccount_not_found_problem import EnrollmentLinkSubaccountNotFoundProblem

body = {'code': 'SUBACCOUNT_NOT_FOUND', 'detail': 'standin', 'title': 'Not Found'}
# Read a EnrollmentLinkSubaccountNotFoundProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_subaccount_not_found_problem = EnrollmentLinkSubaccountNotFoundProblem.from_dict(body)
assert enrollment_link_subaccount_not_found_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_subaccount_not_found_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


