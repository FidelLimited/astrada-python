# BankLinkSyncResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**message** | **str** | Human-readable confirmation message. | [optional] 

## Example

```python
from astrada.banking.models.bank_link_sync_result import BankLinkSyncResult

body = {'message': 'standin'}
# Read a BankLinkSyncResult from a JSON body as the API sends it (the dict json.loads gives).
bank_link_sync_result = BankLinkSyncResult.from_dict(body)
assert bank_link_sync_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_sync_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


