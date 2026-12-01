# NetworkBulkConfirmationCreateParamsCardAdmin

The card program administrator. Astrada emails this person with the answer.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** |  | 
**email** | **str** |  | 

## Example

```python
from astrada.models.network_bulk_confirmation_create_params_card_admin import NetworkBulkConfirmationCreateParamsCardAdmin

body = {'email': 'someone@example.com', 'name': 'x'}
# Read a NetworkBulkConfirmationCreateParamsCardAdmin from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_confirmation_create_params_card_admin = NetworkBulkConfirmationCreateParamsCardAdmin.from_dict(body)
assert network_bulk_confirmation_create_params_card_admin is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_confirmation_create_params_card_admin.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


