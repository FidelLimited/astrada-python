# NetworkBulkConfirmationCompany


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**legal_name** | **str** | The legal name of the company whose card program is being confirmed. | 

## Example

```python
from astrada.models.network_bulk_confirmation_company import NetworkBulkConfirmationCompany

body = {'legalName': 'standin'}
# Read a NetworkBulkConfirmationCompany from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_confirmation_company = NetworkBulkConfirmationCompany.from_dict(body)
assert network_bulk_confirmation_company is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_confirmation_company.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


