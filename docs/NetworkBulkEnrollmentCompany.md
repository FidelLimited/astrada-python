# NetworkBulkEnrollmentCompany


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**legal_name** | **str** | The legal name of the company whose card program is being enrolled. | 

## Example

```python
from astrada.models.network_bulk_enrollment_company import NetworkBulkEnrollmentCompany

body = {'legalName': 'standin'}
# Read a NetworkBulkEnrollmentCompany from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_company = NetworkBulkEnrollmentCompany.from_dict(body)
assert network_bulk_enrollment_company is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_company.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


