# BankLinkList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[BankLink]**](BankLink.md) |  | 
**pagination** | [**CursorPagination**](CursorPagination.md) |  | 

## Example

```python
from astrada.banking.models.bank_link_list import BankLinkList

body = {'items': [{'_links': {'bankAccounts': [{'deprecation': 'standin',
                                                'href': 'standin',
                                                'hreflang': 'standin',
                                                'name': 'standin',
                                                'profile': 'standin',
                                                'templated': True,
                                                'title': 'standin',
                                                'type': 'standin'}],
                              'self': {'deprecation': 'standin',
                                       'href': 'standin',
                                       'hreflang': 'standin',
                                       'name': 'standin',
                                       'profile': 'standin',
                                       'templated': True,
                                       'title': 'standin',
                                       'type': 'standin'}},
                   'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'bankAccounts': [{'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                                     'cards': [{'enrollmentType': 'bank-feed',
                                                'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                                'last4digits': 'x',
                                                'network': 'standin',
                                                'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
                                     'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                     'institutionName': 'standin',
                                     'mask': 'standin',
                                     'name': 'standin',
                                     'noLinkReason': 'bulk_card_owns_mask',
                                     'type': 'standin'}],
                   'completedAt': '2026-01-15T10:00:00Z',
                   'createdAt': '2026-01-15T10:00:00Z',
                   'filters': {'accountTypes': ['checking'], 'linkCustomizationName': 'standin'},
                   'hostedLink': 'standin',
                   'id': 'x',
                   'lastMintFailure': {'at': '2026-01-15T10:00:00Z',
                                       'failedAccountCount': 1,
                                       'kind': 'permanent'},
                   'lastRejection': {'at': '2026-01-15T10:00:00Z', 'institutionName': 'standin'},
                   'linkExpiresAt': '2026-01-15T10:00:00Z',
                   'provider': 'plaid',
                   'state': 'pending',
                   'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
        'pagination': {'cursor': 'standin', 'hasMore': True}}
# Read a BankLinkList from a JSON body as the API sends it (the dict json.loads gives).
bank_link_list = BankLinkList.from_dict(body)
assert bank_link_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


