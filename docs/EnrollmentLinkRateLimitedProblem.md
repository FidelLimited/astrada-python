# EnrollmentLinkRateLimitedProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** |  | 
**detail** | **str** |  | 
**code** | **str** |  | 

## Example

```python
from astrada.models.enrollment_link_rate_limited_problem import EnrollmentLinkRateLimitedProblem

body = {'code': 'RATE_LIMITED', 'detail': 'standin', 'title': 'Too Many Requests'}
# Read a EnrollmentLinkRateLimitedProblem from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_rate_limited_problem = EnrollmentLinkRateLimitedProblem.from_dict(body)
assert enrollment_link_rate_limited_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_rate_limited_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


