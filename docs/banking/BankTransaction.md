# BankTransaction


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**BankTransactionLinks**](BankTransactionLinks.md) |  | 
**id** | **str** | The unique identifier of the bank transaction. | 
**account_id** | **str** | The unique identifier of the account that owns this transaction. | 
**subaccount_id** | **str** | The unique identifier of the subaccount associated with this transaction. | 
**bank_account_id** | **str** | The unique identifier of the bank account this transaction belongs to. | 
**card_id** | **str** | The card whose card transaction this bank transaction is matched to. Stamped when a match is persisted and cleared if a later forced rematch supersedes that match, so it is only ever non-null alongside &#x60;matchId&#x60;. Null while unmatched, including on accounts with linked cards: linking alone never attributes individual bank transactions.  | 
**match_id** | **str** | The identifier of the transaction match, if this bank transaction has been matched to a card transaction. | 
**var_date** | **date** | The date the transaction was posted, in YYYY-MM-DD format. | 
**amount** | **float** | The transaction amount, always positive (&#x60;transactionType&#x60; gives the direction). A decimal amount in the currency&#39;s main unit (for example &#x60;45.00&#x60; USD), not cents. | 
**currency** | **str** | The currency of the transaction following ISO 4217 format. | 
**description** | **str** | The transaction description provided by the financial institution. | 
**merchant_name** | **str** | The name of the merchant. | 
**category** | **List[str]** | The transaction categories assigned by the provider. | 
**transaction_type** | **str** (`astrada.BankTransactionType`) | The type of transaction. - &#x60;debit&#x60;: Money sent (outflow). - &#x60;credit&#x60;: Money received (inflow).  | 
**source** | **str** (`astrada.BankTransactionSource`) | The source of this transaction. - &#x60;PLAID&#x60;: Synced from a connected financial institution via Plaid. - &#x60;UPLOAD&#x60;: Imported from a manually uploaded bank statement. - &#x60;MASTERCARD_US&#x60;: Synced from a connected financial institution via Mastercard Open Finance US. Sandbox only. - &#x60;MASTERCARD_EU&#x60;: Synced from a connected financial institution via Mastercard Open Finance Europe. Sandbox only.  | 
**status** | **str** (`astrada.BankTransactionStatus`) | The lifecycle stage of the bank movement, derived from its match pointer and settlement state. - &#x60;posted&#x60;: Synced, not yet matched. - &#x60;matched&#x60;: Paired to a card transaction without an early settlement of its own (e.g. connector off, or a below-HIGH match): the movement is represented by the card transaction&#39;s network settlement, and any standalone it previously emitted is netted to zero. - &#x60;settled&#x60;: A bank-only movement settled standalone on the unified feed. - &#x60;early_cleared&#x60;: A matched movement settled its card transaction early. - &#x60;superseded&#x60;: A previously bank-only movement was retracted or corrected.  | 
**settlement** | [**BankTransactionSettlement**](BankTransactionSettlement.md) |  | 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.banking.models.bank_transaction import BankTransaction

body = {'_links': {'bankAccount': {'deprecation': 'standin',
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
        'transactionType': 'debit'}
# Read a BankTransaction from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction = BankTransaction.from_dict(body)
assert bank_transaction is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


