# CardSubscriptionListEmbedded

The `_embedded` object of a list response, as the API sends it. The list methods (`list`, `list_all`) unwrap it: their `Page.items` holds what it lists. Kept so code that imports it keeps working.


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_subscriptions** | [**List[CardSubscription]**](CardSubscription.md) |  | 

## Example

```python
from astrada.models.card_subscription_list_embedded import CardSubscriptionListEmbedded

body = {'cardSubscriptions': [{'_embedded': {'card': {'_embedded': {'cardholder': {'_links': {'self': {'href': 'standin'}},
                                                                                   'corporate': {},
                                                                                   'createdAt': '2026-01-15T10:00:00Z',
                                                                                   'email': 'someone@example.com',
                                                                                   'firstName': 'standin',
                                                                                   'lastName': 'standin',
                                                                                   'postalCode': 'standin',
                                                                                   'updatedAt': '2026-01-15T10:00:00Z'}},
                                                      '_links': {'cardholder': {'deprecation': 'standin',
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
                                                      'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                                      'country': 'USA',
                                                      'createdAt': '2026-01-15T10:00:00Z',
                                                      'expiryMonth': 1,
                                                      'expiryYear': 1,
                                                      'first6digits': 'standin',
                                                      'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                                      'last4digits': 'standin',
                                                      'network': 'visa',
                                                      'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                                      'updatedAt': '2026-01-15T10:00:00Z'},
                                             'cardholder': {'_links': {'self': {'deprecation': 'standin',
                                                                                'href': 'standin',
                                                                                'hreflang': 'standin',
                                                                                'name': 'standin',
                                                                                'profile': 'standin',
                                                                                'templated': True,
                                                                                'title': 'standin',
                                                                                'type': 'standin'}},
                                                            'corporate': {'alternativeEmployeeId': 'standin',
                                                                          'employeeId': 'standin',
                                                                          'id': 'standin',
                                                                          'legalEntity': {'id': 'x',
                                                                                          'name': 'x'},
                                                                          'networkToken': 'x'},
                                                            'createdAt': '2026-01-15T10:00:00Z',
                                                            'email': 'someone@example.com',
                                                            'firstName': 'standin',
                                                            'lastName': 'standin',
                                                            'postalCode': 'standin',
                                                            'updatedAt': '2026-01-15T10:00:00Z'}},
                               '_links': {'bankAccount': {'deprecation': 'standin',
                                                          'href': 'standin',
                                                          'hreflang': 'standin',
                                                          'name': 'standin',
                                                          'profile': 'standin',
                                                          'templated': True,
                                                          'title': 'standin',
                                                          'type': 'standin'},
                                          'card': {'deprecation': 'standin',
                                                   'href': 'standin',
                                                   'hreflang': 'standin',
                                                   'name': 'standin',
                                                   'profile': 'standin',
                                                   'templated': True,
                                                   'title': 'standin',
                                                   'type': 'standin'},
                                          'networkBulkFeed': {'deprecation': 'standin',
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
                                          'verifications': {'deprecation': 'standin',
                                                            'href': 'standin',
                                                            'hreflang': 'standin',
                                                            'name': 'standin',
                                                            'profile': 'standin',
                                                            'templated': True,
                                                            'title': 'standin',
                                                            'type': 'standin'}},
                               'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'createdAt': '2026-01-15T10:00:00Z',
                               'customerReferenceId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'deactivationReason': 'card_lost',
                               'effectiveDate': '2026-01-15T10:00:00Z',
                               'enrollmentType': 'cardholder-single',
                               'expirationDate': '2026-01-15T10:00:00Z',
                               'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'networkBulkFeedId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'state': 'creating',
                               'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'updatedAt': '2026-01-15T10:00:00Z'}]}
# Read a CardSubscriptionListEmbedded from a JSON body as the API sends it (the dict json.loads gives).
card_subscription_list_embedded = CardSubscriptionListEmbedded.from_dict(body)
assert card_subscription_list_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_subscription_list_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


