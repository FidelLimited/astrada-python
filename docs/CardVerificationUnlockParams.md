# CardVerificationUnlockParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_id** | **str** | Identifier of the card whose attempt lockout to clear. | 

## Example

```python
from astrada.models.card_verification_unlock_params import CardVerificationUnlockParams

body = {'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a CardVerificationUnlockParams from a JSON body as the API sends it (the dict json.loads gives).
card_verification_unlock_params = CardVerificationUnlockParams.from_dict(body)
assert card_verification_unlock_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_verification_unlock_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


