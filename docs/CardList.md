# CardList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**OffsetPageLinks**](OffsetPageLinks.md) |  | 
**embedded** | [**CardListEmbedded**](CardListEmbedded.md) |  | 
**total_items** | **int** | Total number of cards matching the search criteria | 

## Example

```python
from astrada.models.card_list import CardList

body = {'_embedded': {'cards': [{'_embedded': {'cardholder': {'_links': {'self': {'href': 'standin'}},
                                                              'corporate': {'alternativeEmployeeId': 'standin',
                                                                            'employeeId': 'standin',
                                                                            'id': 'standin',
                                                                            'legalEntity': {},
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
                                 'updatedAt': '2026-01-15T10:00:00Z'}]},
        '_links': {'first': {'deprecation': 'standin',
                             'href': 'standin',
                             'hreflang': 'standin',
                             'name': 'standin',
                             'profile': 'standin',
                             'templated': True,
                             'title': 'standin',
                             'type': 'standin'},
                   'last': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'},
                   'next': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'},
                   'prev': {'deprecation': 'standin',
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
        'totalItems': 1}
# Read a CardList from a JSON body as the API sends it (the dict json.loads gives).
card_list = CardList.from_dict(body)
assert card_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


