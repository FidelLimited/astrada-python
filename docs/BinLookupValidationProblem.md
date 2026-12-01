# BinLookupValidationProblem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**detail** | **str** |  | 
**title** | **str** |  | 
**errors** | [**List[BinLookupValidationProblemItem]**](BinLookupValidationProblemItem.md) |  | [optional] 

## Example

```python
from astrada.models.bin_lookup_validation_problem import BinLookupValidationProblem

body = {'detail': 'standin',
        'errors': [{'detail': 'standin', 'instance': 'standin', 'title': 'standin'}],
        'title': 'standin'}
# Read a BinLookupValidationProblem from a JSON body as the API sends it (the dict json.loads gives).
bin_lookup_validation_problem = BinLookupValidationProblem.from_dict(body)
assert bin_lookup_validation_problem is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bin_lookup_validation_problem.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


