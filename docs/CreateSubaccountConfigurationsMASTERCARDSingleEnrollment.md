# CreateSubaccountConfigurationsMASTERCARDSingleEnrollment


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**blocked_card_types** | **List[str]** (items: `astrada.CardType`) | Card types blocked for Mastercard single enrollment. The account&#39;s defaults for this network and enrollment mode are always added, so the stored list can include values that were not sent. | [optional] 
**blocked_funding_card_types** | **List[str]** (items: `astrada.FundingType`) | Funding card types blocked for Mastercard single enrollment. The account&#39;s defaults for this network and enrollment mode are always added, so the stored list can include values that were not sent. | [optional] 

## Example

```python
from astrada.models.create_subaccount_configurations_mastercard_single_enrollment import CreateSubaccountConfigurationsMASTERCARDSingleEnrollment

body = {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT']}
# Read a CreateSubaccountConfigurationsMASTERCARDSingleEnrollment from a JSON body as the API sends it (the dict json.loads gives).
create_subaccount_configurations_mastercard_single_enrollment = CreateSubaccountConfigurationsMASTERCARDSingleEnrollment.from_dict(body)
assert create_subaccount_configurations_mastercard_single_enrollment is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(create_subaccount_configurations_mastercard_single_enrollment.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


