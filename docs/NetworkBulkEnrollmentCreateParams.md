# NetworkBulkEnrollmentCreateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**request_id** | **str** | Optional. Your idempotency key for this enrollment, unique per account. Repeating the request with a &#x60;requestId&#x60; that was already used returns the stored enrollment, whole and unchanged, with &#x60;200&#x60; instead of creating a second one with &#x60;201&#x60;. A request without a &#x60;requestId&#x60; is never a replay: it creates a new enrollment unless its program already has an open kickoff, which answers &#x60;200&#x60; with that kickoff&#39;s summary.  | [optional] 
**subaccount_id** | **str** | The subaccount the card program enrolls into. Must belong to the calling account. | 
**network** | **str** (`astrada.NetworkCode`) | The network of the card program. | 
**bin** | **str** | The leading 6 to 11 digits of the card that opened the kickoff. | 
**bin_info** | [**NetworkBulkEnrollmentCreateParamsBinInfo**](NetworkBulkEnrollmentCreateParamsBinInfo.md) |  | [optional] 
**company** | [**NetworkBulkCompanyParams**](NetworkBulkCompanyParams.md) |  | 
**card_admin** | [**NetworkBulkEnrollmentCreateParamsCardAdmin**](NetworkBulkEnrollmentCreateParamsCardAdmin.md) |  | 
**bank_contact** | [**NetworkBulkBankContactParams**](NetworkBulkBankContactParams.md) |  | [optional] 
**card_count_band** | **str** (`astrada.CardCountBand`) | Optional. The estimated number of cards in the program, as a band. An estimate helps the bank size the file. | [optional] 
**card_count** | **int** | Optional. The estimated number of cards in the program. When sent, it decides the stored &#x60;cardCountBand&#x60;, even if &#x60;cardCountBand&#x60; is also sent. | [optional] 
**outreach** | **str** (`astrada.NetworkBulkEnrollmentOutreach`) | Who contacts the bank. &#x60;astrada&#x60;: Astrada reaches out to the bank, copying the company and the card admin. &#x60;self&#x60;: the company emails the bank itself and copies onboarding@astrada.co so Astrada can guide the setup.  | 
**consent** | [**NetworkBulkEnrollmentCreateParamsConsent**](NetworkBulkEnrollmentCreateParamsConsent.md) |  | 
**customer_reference_id** | **str** | Optional. Your own id for this enrollment, echoed back on the resource. | [optional] 

## Example

```python
from astrada.models.network_bulk_enrollment_create_params import NetworkBulkEnrollmentCreateParams

body = {'bankContact': {'email': 'someone@example.com', 'name': 'x'},
        'bin': 'x',
        'binInfo': {'fundingType': 'standin',
                    'issuerCountry': 'standin',
                    'issuerName': 'standin',
                    'type': 'standin'},
        'cardAdmin': {'email': 'someone@example.com', 'name': 'x'},
        'cardCount': 1,
        'cardCountBand': '1-50',
        'company': {'legalName': 'x'},
        'consent': {'accepted': True, 'version': 'x'},
        'customerReferenceId': 'x',
        'network': 'AMEX',
        'outreach': 'astrada',
        'requestId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a NetworkBulkEnrollmentCreateParams from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_create_params = NetworkBulkEnrollmentCreateParams.from_dict(body)
assert network_bulk_enrollment_create_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_create_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


