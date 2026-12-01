# NetworkBulkBankContact

The company's relationship contact at the issuing bank. `null` when not provided.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** |  | 
**email** | **str** |  | 

## Example

```python
from astrada.models.network_bulk_bank_contact import NetworkBulkBankContact

body = {'email': 'someone@example.com', 'name': 'standin'}
# Read a NetworkBulkBankContact from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_bank_contact = NetworkBulkBankContact.from_dict(body)
assert network_bulk_bank_contact is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_bank_contact.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


