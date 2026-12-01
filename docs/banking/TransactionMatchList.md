# TransactionMatchList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[TransactionMatch]**](TransactionMatch.md) |  | 
**pagination** | [**CursorPagination**](CursorPagination.md) |  | 

## Example

```python
from astrada.banking.models.transaction_match_list import TransactionMatchList

body = {'items': [{'_links': {'bankTransaction': {'deprecation': 'standin',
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
                              'cardTransaction': {'deprecation': 'standin',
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
                   'bankTransaction': {'amount': 1.0,
                                       'currency': 'standin',
                                       'date': 'standin',
                                       'description': 'standin',
                                       'merchantName': 'standin'},
                   'bankTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'cardTransaction': {'amount': 1.0,
                                       'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                       'currency': 'standin',
                                       'date': 'standin',
                                       'descriptor': 'standin'},
                   'cardTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'confidence': 'HIGH',
                   'createdAt': '2026-01-15T10:00:00Z',
                   'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'reasons': [{'bankValue': 'standin',
                                'cardValue': 'standin',
                                'diff': 1.0,
                                'message': 'standin',
                                'score': 1.0,
                                'type': 'Amount'}],
                   'score': 0.0,
                   'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
        'pagination': {'cursor': 'standin', 'hasMore': True}}
# Read a TransactionMatchList from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_list = TransactionMatchList.from_dict(body)
assert transaction_match_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


