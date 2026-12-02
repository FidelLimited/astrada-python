# NetworkBulkEnrollment


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**NetworkBulkEnrollmentLinks**](NetworkBulkEnrollmentLinks.md) |  | 
**id** | **str** | The unique identifier of this network bulk enrollment. | 
**subaccount_id** | **str** | The unique identifier of the subaccount the card program enrolls into. | 
**network** | **str** (`astrada.NetworkCode`) | The network of the card program. | 
**bin** | **str** | The leading 6 to 11 digits of the card that opened the kickoff, exactly as submitted. | 
**bin_info** | [**NetworkBulkEnrollmentBinInfo**](NetworkBulkEnrollmentBinInfo.md) |  | 
**company** | [**NetworkBulkEnrollmentCompany**](NetworkBulkEnrollmentCompany.md) |  | 
**card_admin** | [**NetworkBulkEnrollmentCardAdmin**](NetworkBulkEnrollmentCardAdmin.md) |  | 
**bank_contact** | [**NetworkBulkBankContact**](NetworkBulkBankContact.md) |  | 
**card_count_band** | **str** (`astrada.CardCountBand`) | The estimated number of cards in the program, as a band. &#x60;null&#x60; when not provided. | 
**outreach** | **str** (`astrada.NetworkBulkEnrollmentOutreach`) | Who contacts the bank. &#x60;astrada&#x60;: Astrada reaches out to the bank, copying the company and the card admin. &#x60;self&#x60;: the company emails the bank itself and copies onboarding@astrada.co so Astrada can guide the setup.  | 
**consent** | [**NetworkBulkEnrollmentConsent**](NetworkBulkEnrollmentConsent.md) |  | 
**state** | **str** (`astrada.NetworkBulkEnrollmentState`) | &#x60;requested&#x60; until a network bulk feed is registered with this enrollment&#39;s id, then &#x60;feed-created&#x60;. Astrada does not set &#x60;cancelled&#x60; today. A kickoff that is never followed by a feed keeps &#x60;requested&#x60;, also after its 90 days (see &#x60;POST /network-bulk-enrollments&#x60;).  | 
**network_bulk_feed_id** | **str** | The network bulk feed registered with this enrollment&#39;s id on &#x60;POST /network-bulk-feeds&#x60;. &#x60;null&#x60; until then. | 
**customer_reference_id** | **str** | An optional id passed by the customer to associate a context with the enrollment. &#x60;null&#x60; when not provided. | 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when this resource was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.network_bulk_enrollment import NetworkBulkEnrollment

body = {'_links': {'networkBulkFeed': {'deprecation': 'standin',
                                       'href': 'standin',
                                       'hreflang': 'standin',
                                       'name': 'standin',
                                       'profile': 'standin',
                                       'templated': True,
                                       'title': 'standin',
                                       'type': 'standin'},
                   'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'bankContact': {'email': 'someone@example.com', 'name': 'standin'},
        'bin': 'x',
        'binInfo': {'fundingType': 'standin',
                    'issuerCountry': 'standin',
                    'issuerName': 'standin',
                    'type': 'standin'},
        'cardAdmin': {'email': 'someone@example.com', 'name': 'standin'},
        'cardCountBand': '1-50',
        'company': {'legalName': 'standin'},
        'consent': {'acceptedAt': '2026-01-15T10:00:00Z', 'version': 'standin'},
        'createdAt': '2026-01-15T10:00:00Z',
        'customerReferenceId': 'standin',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'network': 'AMEX',
        'networkBulkFeedId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'outreach': 'astrada',
        'state': 'requested',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a NetworkBulkEnrollment from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment = NetworkBulkEnrollment.from_dict(body)
assert network_bulk_enrollment is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


