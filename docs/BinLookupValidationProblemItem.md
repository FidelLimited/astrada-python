# BinLookupValidationProblemItem

One problem found in a BIN lookup request.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**instance** | **str** | The part of the request the problem is about. | [optional] 
**title** | **str** |  | 
**detail** | **str** |  | 

## Example

```python
from astrada.models.bin_lookup_validation_problem_item import BinLookupValidationProblemItem

body = {'detail': 'standin', 'instance': 'standin', 'title': 'standin'}
# Read a BinLookupValidationProblemItem from a JSON body as the API sends it (the dict json.loads gives).
bin_lookup_validation_problem_item = BinLookupValidationProblemItem.from_dict(body)
assert bin_lookup_validation_problem_item is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bin_lookup_validation_problem_item.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


