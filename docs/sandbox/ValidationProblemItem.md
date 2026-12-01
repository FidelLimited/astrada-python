# ValidationProblemItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**instance** | **str** | The field the problem is about, as &#x60;/&#x60; and the field&#39;s name, such as &#x60;/url&#x60;. For a field inside an object only the last name is given. Absent when the problem is about the whole request. | [optional] 
**title** | **str** |  | 
**detail** | **str** |  | 

## Example

```python
from astrada.sandbox.models.validation_problem_item import ValidationProblemItem

body = {'detail': 'standin', 'instance': 'standin', 'title': 'standin'}
# Read a ValidationProblemItem from a JSON body as the API sends it (the dict json.loads gives).
validation_problem_item = ValidationProblemItem.from_dict(body)
assert validation_problem_item is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(validation_problem_item.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


