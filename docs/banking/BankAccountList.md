# BankAccountList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[BankAccount]**](BankAccount.md) |  | 
**pagination** | [**CursorPagination**](CursorPagination.md) |  | 

## Example

```python
from astrada.banking.models.bank_account_list import BankAccountList

body = {'items': [{'_links': {'bankLink': {'deprecation': 'standin',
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
                              'transactions': {'deprecation': 'standin',
                                               'href': 'standin',
                                               'hreflang': 'standin',
                                               'name': 'standin',
                                               'profile': 'standin',
                                               'templated': True,
                                               'title': 'standin',
                                               'type': 'standin'}},
                   'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'bankLinkId': 'standin',
                   'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                   'cards': [{'enrollmentType': 'bank-feed',
                              'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                              'last4digits': 'x',
                              'network': 'standin',
                              'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
                   'createdAt': '2026-01-15T10:00:00Z',
                   'currency': 'xxx',
                   'externalId': 'standin',
                   'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'institutionHealth': {'errorInstitution': 1.0,
                                         'errorProvider': 1.0,
                                         'incidents': [{'endedAt': 'standin',
                                                        'startedAt': 'standin',
                                                        'status': 'standin',
                                                        'title': 'standin',
                                                        'update': 'standin'}],
                                         'observedAt': '2026-01-15T10:00:00Z',
                                         'refreshInterval': 'NORMAL',
                                         'success': 1.0},
                   'institutionId': 'standin',
                   'institutionLastCheckedAt': '2026-01-15T10:00:00Z',
                   'institutionLastFailedAt': '2026-01-15T10:00:00Z',
                   'institutionName': 'standin',
                   'lastSyncedAt': '2026-01-15T10:00:00Z',
                   'mask': 'standin',
                   'name': 'standin',
                   'noLinkReason': 'bulk_card_owns_mask',
                   'state': 'active',
                   'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'subscriptionState': 'active',
                   'subtype': 'standin',
                   'type': 'checking',
                   'updatedAt': '2026-01-15T10:00:00Z'}],
        'pagination': {'cursor': 'standin', 'hasMore': True}}
# Read a BankAccountList from a JSON body as the API sends it (the dict json.loads gives).
bank_account_list = BankAccountList.from_dict(body)
assert bank_account_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


