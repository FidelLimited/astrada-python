# CardVerificationUnlockResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**unlocked** | **bool** | Always &#x60;true&#x60; on success. | 
**cleared** | **bool** | &#x60;true&#x60; when the card had failed attempts on record (locked or not) and they were cleared. &#x60;false&#x60; when there was nothing to clear (the idempotent no-op case).  | 

## Example

```python
from astrada.models.card_verification_unlock_result import CardVerificationUnlockResult

body = {'cleared': True, 'unlocked': True}
# Read a CardVerificationUnlockResult from a JSON body as the API sends it (the dict json.loads gives).
card_verification_unlock_result = CardVerificationUnlockResult.from_dict(body)
assert card_verification_unlock_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_verification_unlock_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


