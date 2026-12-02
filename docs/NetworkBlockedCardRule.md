# NetworkBlockedCardRule

A platform rule that blocks enrollment of matching cards on one network.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_type** | **str** (`astrada.CardType`) | The BIN &#x60;type&#x60; this rule blocks. | 
**funding_types** | **List[str]** (items: `astrada.FundingType`) | The BIN &#x60;fundingType&#x60; values this rule blocks. Omitted or empty means every funding type. | [optional] 

## Example

```python
from astrada.models.network_blocked_card_rule import NetworkBlockedCardRule

body = {'cardType': 'COMMERCIAL', 'fundingTypes': ['CREDIT']}
# Read a NetworkBlockedCardRule from a JSON body as the API sends it (the dict json.loads gives).
network_blocked_card_rule = NetworkBlockedCardRule.from_dict(body)
assert network_blocked_card_rule is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_blocked_card_rule.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


