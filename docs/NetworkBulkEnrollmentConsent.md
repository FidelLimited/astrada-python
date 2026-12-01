# NetworkBulkEnrollmentConsent


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**accepted_at** | **datetime** | When the consent was recorded, which is the server time of the create request, in UTC, following ISO 8601 format. | 
**version** | **str** | The version of the consent wording that was accepted, as sent by the client (for example &#x60;kickoff-consent-v1&#x60;). | 

## Example

```python
from astrada.models.network_bulk_enrollment_consent import NetworkBulkEnrollmentConsent

body = {'acceptedAt': '2026-01-15T10:00:00Z', 'version': 'standin'}
# Read a NetworkBulkEnrollmentConsent from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_consent = NetworkBulkEnrollmentConsent.from_dict(body)
assert network_bulk_enrollment_consent is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_consent.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


