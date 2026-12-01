# NetworkBulkBankContactParams

Optional. The company's relationship contact at the issuing bank.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** |  | 
**email** | **str** |  | 

## Example

```python
from astrada.models.network_bulk_bank_contact_params import NetworkBulkBankContactParams

body = {'email': 'someone@example.com', 'name': 'x'}
# Read a NetworkBulkBankContactParams from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_bank_contact_params = NetworkBulkBankContactParams.from_dict(body)
assert network_bulk_bank_contact_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_bank_contact_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


