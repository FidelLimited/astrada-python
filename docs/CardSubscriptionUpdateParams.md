# CardSubscriptionUpdateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**state** | **str** (`astrada.CardSubscriptionState`) |  | 
**deactivation_reason** | [**CardSubscriptionDeactivationReason**](CardSubscriptionDeactivationReason.md) (`astrada.CardSubscriptionDeactivationReason`) | Optional reason for the deactivation. Only accepted together with &#x60;state: deactivated&#x60;; sending it on its own returns &#x60;400&#x60;. Returned in the &#x60;deactivationReason&#x60; field of the card subscription.  | [optional] 

## Example

```python
from astrada.models.card_subscription_update_params import CardSubscriptionUpdateParams

body = {'deactivationReason': 'card_lost', 'state': 'deactivated'}
# Read a CardSubscriptionUpdateParams from a JSON body as the API sends it (the dict json.loads gives).
card_subscription_update_params = CardSubscriptionUpdateParams.from_dict(body)
assert card_subscription_update_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_subscription_update_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


