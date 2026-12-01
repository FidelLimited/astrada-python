# BankTransactionList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[BankTransaction]**](BankTransaction.md) |  | 
**pagination** | [**CursorPagination**](CursorPagination.md) |  | 

## Example

```python
from astrada.banking.models.bank_transaction_list import BankTransactionList

body = {'items': [{'_links': {'bankAccount': {'deprecation': 'standin',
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
                              'match': {'deprecation': 'standin',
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
                   'amount': 1.0,
                   'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'category': ['standin'],
                   'createdAt': '2026-01-15T10:00:00Z',
                   'currency': 'xxx',
                   'date': '2026-01-15',
                   'description': 'standin',
                   'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'matchId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'merchantName': 'standin',
                   'settlement': {'emissionType': 'early_clearing',
                                  'emittedAt': '2026-01-15T10:00:00Z',
                                  'state': 'settled',
                                  'supersededAt': '2026-01-15T10:00:00Z'},
                   'source': 'PLAID',
                   'status': 'posted',
                   'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                   'transactionType': 'debit'}],
        'pagination': {'cursor': 'standin', 'hasMore': True}}
# Read a BankTransactionList from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_list = BankTransactionList.from_dict(body)
assert bank_transaction_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


