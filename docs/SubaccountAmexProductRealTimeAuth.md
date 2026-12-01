# SubaccountAmexProductRealTimeAuth


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**enabled** | **bool** |  | [optional] 

## Example

```python
from astrada.models.subaccount_amex_product_real_time_auth import SubaccountAmexProductRealTimeAuth

body = {'enabled': True}
# Read a SubaccountAmexProductRealTimeAuth from a JSON body as the API sends it (the dict json.loads gives).
subaccount_amex_product_real_time_auth = SubaccountAmexProductRealTimeAuth.from_dict(body)
assert subaccount_amex_product_real_time_auth is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_amex_product_real_time_auth.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


