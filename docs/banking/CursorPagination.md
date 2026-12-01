# CursorPagination


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**cursor** | **str** | Cursor to use for the next page of results. | [optional] 
**has_more** | **bool** | Whether there are more results available. | 

## Example

```python
from astrada.banking.models.cursor_pagination import CursorPagination

body = {'cursor': 'standin', 'hasMore': True}
# Read a CursorPagination from a JSON body as the API sends it (the dict json.loads gives).
cursor_pagination = CursorPagination.from_dict(body)
assert cursor_pagination is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(cursor_pagination.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


