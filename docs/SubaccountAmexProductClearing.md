# SubaccountAmexProductClearing


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**enabled** | **bool** |  | [optional] 

## Example

```python
from astrada.models.subaccount_amex_product_clearing import SubaccountAmexProductClearing

body = {'enabled': True}
# Read a SubaccountAmexProductClearing from a JSON body as the API sends it (the dict json.loads gives).
subaccount_amex_product_clearing = SubaccountAmexProductClearing.from_dict(body)
assert subaccount_amex_product_clearing is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_amex_product_clearing.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


