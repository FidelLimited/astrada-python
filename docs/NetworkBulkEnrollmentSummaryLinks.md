# NetworkBulkEnrollmentSummaryLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) | The open kickoff (&#x60;/network-bulk-enrollments/{id}&#x60;). A token with &#x60;network-bulk-enrollments:read&#x60; or &#x60;network-bulk-feeds:read&#x60; can follow it to the full enrollment; any other token gets &#x60;403&#x60;.  | 

## Example

```python
from astrada.models.network_bulk_enrollment_summary_links import NetworkBulkEnrollmentSummaryLinks

body = {'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'}}
# Read a NetworkBulkEnrollmentSummaryLinks from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_summary_links = NetworkBulkEnrollmentSummaryLinks.from_dict(body)
assert network_bulk_enrollment_summary_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_summary_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


