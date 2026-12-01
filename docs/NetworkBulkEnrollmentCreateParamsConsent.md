# NetworkBulkEnrollmentCreateParamsConsent

The card admin's approval for the company and Astrada to start bulk enrollment with the bank, including contacting the bank on the company's behalf.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**accepted** | **bool** | Must be &#x60;true&#x60;. The request is rejected with a 400 otherwise. | 
**version** | **str** | Your own id for the consent wording that was accepted, for example &#x60;kickoff-consent-v2&#x60;. Stored as an opaque string. | 

## Example

```python
from astrada.models.network_bulk_enrollment_create_params_consent import NetworkBulkEnrollmentCreateParamsConsent

body = {'accepted': True, 'version': 'x'}
# Read a NetworkBulkEnrollmentCreateParamsConsent from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_create_params_consent = NetworkBulkEnrollmentCreateParamsConsent.from_dict(body)
assert network_bulk_enrollment_create_params_consent is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_create_params_consent.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


