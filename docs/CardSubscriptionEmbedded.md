# CardSubscriptionEmbedded

Related resources inlined on request with the `expand` query parameter (`?expand=card,cardholder`). A key is present only when it was requested and the related resource exists; each embedded body is identical to the one served by the resource's own endpoint. Absent entirely when `expand` is not sent. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card** | [**Card**](Card.md) |  | [optional] 
**cardholder** | [**Cardholder**](Cardholder.md) |  | [optional] 

## Example

```python
from astrada.models.card_subscription_embedded import CardSubscriptionEmbedded

body = {'card': {'_embedded': {'cardholder': {'_links': {'self': {'deprecation': 'standin',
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
                                                            'legalEntity': {'id': 'x', 'name': 'x'},
                                                            'networkToken': 'x'},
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
                                     'legalEntity': {'id': 'x', 'name': 'x'},
                                     'networkToken': 'x'},
                       'createdAt': '2026-01-15T10:00:00Z',
                       'email': 'someone@example.com',
                       'firstName': 'standin',
                       'lastName': 'standin',
                       'postalCode': 'standin',
                       'updatedAt': '2026-01-15T10:00:00Z'}}
# Read a CardSubscriptionEmbedded from a JSON body as the API sends it (the dict json.loads gives).
card_subscription_embedded = CardSubscriptionEmbedded.from_dict(body)
assert card_subscription_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_subscription_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


