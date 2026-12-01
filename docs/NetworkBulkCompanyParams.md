# NetworkBulkCompanyParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**legal_name** | **str** | The company&#39;s legal name, exactly as it reads on the card agreement. | 

## Example

```python
from astrada.models.network_bulk_company_params import NetworkBulkCompanyParams

body = {'legalName': 'x'}
# Read a NetworkBulkCompanyParams from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_company_params = NetworkBulkCompanyParams.from_dict(body)
assert network_bulk_company_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_company_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


