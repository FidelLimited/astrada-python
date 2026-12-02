# SubaccountConfigurationMASTERCARDSingleEnrollment


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**countries** | **List[str]** | List of countries supported for Mastercard single enrollment | [deprecated list of values: The API takes any value here now; this enum keeps the values the SDK released, until the next major version.]
**blocked_card_types** | **List[str]** (items: `astrada.CardType`) | Card types blocked for Mastercard single enrollment. The account&#39;s defaults for this network and enrollment mode are always added, so the stored list can include values that were not sent. | 
**blocked_funding_card_types** | **List[str]** (items: `astrada.FundingType`) | Funding card types blocked for Mastercard single enrollment. The account&#39;s defaults for this network and enrollment mode are always added, so the stored list can include values that were not sent. | 

## Example

```python
from astrada.models.subaccount_configuration_mastercard_single_enrollment import SubaccountConfigurationMASTERCARDSingleEnrollment

body = {'blockedCardTypes': ['CONSUMER'], 'blockedFundingCardTypes': ['DEBIT'], 'countries': ['GBR']}
# Read a SubaccountConfigurationMASTERCARDSingleEnrollment from a JSON body as the API sends it (the dict json.loads gives).
subaccount_configuration_mastercard_single_enrollment = SubaccountConfigurationMASTERCARDSingleEnrollment.from_dict(body)
assert subaccount_configuration_mastercard_single_enrollment is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_configuration_mastercard_single_enrollment.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


