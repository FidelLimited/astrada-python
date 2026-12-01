# BankSubscriptionList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[BankSubscription]**](BankSubscription.md) |  | 
**pagination** | [**CursorPagination**](CursorPagination.md) |  | 

## Example

```python
from astrada.banking.models.bank_subscription_list import BankSubscriptionList

body = {'items': [{'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'authErrorFirstSeenAt': '2026-01-15T10:00:00Z',
                   'connectionId': 'standin',
                   'createdAt': '2026-01-15T10:00:00Z',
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
                   'institutionLastCheckedAt': '2026-01-15T10:00:00Z',
                   'institutionLastFailedAt': '2026-01-15T10:00:00Z',
                   'institutionName': 'standin',
                   'lastSyncedAt': '2026-01-15T10:00:00Z',
                   'provider': 'PLAID',
                   'state': 'active',
                   'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'syncCursor': 'standin',
                   'updatedAt': '2026-01-15T10:00:00Z',
                   'webhook': {'status': 'pending', 'url': 'standin'}}],
        'pagination': {'cursor': 'standin', 'hasMore': True}}
# Read a BankSubscriptionList from a JSON body as the API sends it (the dict json.loads gives).
bank_subscription_list = BankSubscriptionList.from_dict(body)
assert bank_subscription_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_subscription_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


