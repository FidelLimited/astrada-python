# SubaccountAmexProduct

The American Express data Astrada has turned on for your account, the same on every subaccount. Only Astrada sets it; `null` means neither is on. `clearing` is transactions from American Express's card file; `realTimeAuth` is American Express authorizations as they happen (US only, by approval). 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**clearing** | [**SubaccountAmexProductClearing**](SubaccountAmexProductClearing.md) |  | [optional] 
**real_time_auth** | [**SubaccountAmexProductRealTimeAuth**](SubaccountAmexProductRealTimeAuth.md) |  | [optional] 

## Example

```python
from astrada.models.subaccount_amex_product import SubaccountAmexProduct

body = {'clearing': {'enabled': True}, 'realTimeAuth': {'enabled': True}}
# Read a SubaccountAmexProduct from a JSON body as the API sends it (the dict json.loads gives).
subaccount_amex_product = SubaccountAmexProduct.from_dict(body)
assert subaccount_amex_product is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_amex_product.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


