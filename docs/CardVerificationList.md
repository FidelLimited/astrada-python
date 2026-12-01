# CardVerificationList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**SelfLinks**](SelfLinks.md) |  | 
**embedded** | [**CardVerificationListEmbedded**](CardVerificationListEmbedded.md) |  | 
**total_items** | **int** |  | 

## Example

```python
from astrada.models.card_verification_list import CardVerificationList

body = {'_embedded': {'cardVerifications': [{'_links': {'currentStep': {'deprecation': 'standin',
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
                                                                 'type': 'standin'},
                                                        'steps': {'deprecation': 'standin',
                                                                  'href': 'standin',
                                                                  'hreflang': 'standin',
                                                                  'name': 'standin',
                                                                  'profile': 'standin',
                                                                  'templated': True,
                                                                  'title': 'standin',
                                                                  'type': 'standin'}},
                                             'authenticationFlow': 'challenge',
                                             'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                             'clientSecret': 'standin',
                                             'createdAt': '2026-01-15T10:00:00Z',
                                             'currentStepId': 'fingerprint',
                                             'failureReason': {'acsReferences': {'acsReferenceNumber': 'standin',
                                                                                 'acsTransactionId': 'standin',
                                                                                 'dsTransactionId': 'standin'},
                                                               'adviceCode': 'standin',
                                                               'category': 'authentication_declined',
                                                               'code': 'standin',
                                                               'description': 'standin',
                                                               'issuerMessage': 'standin',
                                                               'providerMessage': 'standin',
                                                               'retryable': True},
                                             'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                             'state': 'completed',
                                             'stripePublishableKey': 'standin',
                                             'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                             'type': '3DS',
                                             'updatedAt': '2026-01-15T10:00:00Z'}]},
        '_links': {'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'totalItems': 1}
# Read a CardVerificationList from a JSON body as the API sends it (the dict json.loads gives).
card_verification_list = CardVerificationList.from_dict(body)
assert card_verification_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_verification_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


