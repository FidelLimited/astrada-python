# BankLinkLastRejection

Present while `state` is `pending` after a completion attempt was refused because the connected institution is not allowed for this link (for example, a non-Amex institution on an Amex-restricted link). The link can still be completed by reconnecting with an allowed institution; a successful completion clears this field. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**institution_name** | **str** | Display name of the refused institution. | [optional] 
**at** | **datetime** | When the refusal happened, in UTC, following ISO 8601 format. | [optional] 

## Example

```python
from astrada.banking.models.bank_link_last_rejection import BankLinkLastRejection

body = {'at': '2026-01-15T10:00:00Z', 'institutionName': 'standin'}
# Read a BankLinkLastRejection from a JSON body as the API sends it (the dict json.loads gives).
bank_link_last_rejection = BankLinkLastRejection.from_dict(body)
assert bank_link_last_rejection is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_last_rejection.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


