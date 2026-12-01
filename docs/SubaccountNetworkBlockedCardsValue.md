# SubaccountNetworkBlockedCardsValue


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**single_enrollment** | [**List[NetworkBlockedCardRule]**](NetworkBlockedCardRule.md) | Rules applied to single (SDK or API) enrollment on this network. | [optional] 
**bulk_enrollment** | [**List[NetworkBlockedCardRule]**](NetworkBlockedCardRule.md) | Rules applied to bulk enrollment on this network. | [optional] 

## Example

```python
from astrada.models.subaccount_network_blocked_cards_value import SubaccountNetworkBlockedCardsValue

body = {'bulk-enrollment': [{'cardType': 'COMMERCIAL', 'fundingTypes': ['CREDIT']}],
        'single-enrollment': [{'cardType': 'COMMERCIAL', 'fundingTypes': ['CREDIT']}]}
# Read a SubaccountNetworkBlockedCardsValue from a JSON body as the API sends it (the dict json.loads gives).
subaccount_network_blocked_cards_value = SubaccountNetworkBlockedCardsValue.from_dict(body)
assert subaccount_network_blocked_cards_value is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_network_blocked_cards_value.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


