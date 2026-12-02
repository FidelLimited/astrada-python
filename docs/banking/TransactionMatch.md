# TransactionMatch


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**TransactionMatchLinks**](TransactionMatchLinks.md) |  | 
**id** | **str** | The unique identifier of the transaction match. | 
**account_id** | **str** | The unique identifier of the account that owns this match. | 
**subaccount_id** | **str** | The unique identifier of the subaccount associated with this match. | 
**card_transaction_id** | **str** | The identifier of the matched card transaction message (the message the bank posting was matched against, for example the authorization). It is the &#x60;id&#x60; carried by &#x60;transactionmessage.created&#x60; and appears in &#x60;_embedded.messages[].id&#x60; on the unified transaction; it is not the unified transaction&#39;s own &#x60;id&#x60;. | 
**bank_transaction_id** | **str** | The unique identifier of the matched bank transaction. | 
**confidence** | **str** (`astrada.TransactionMatchConfidence`) | The confidence level of the match. - &#x60;HIGH&#x60;: Score &gt;&#x3D; 0.70 - &#x60;MEDIUM&#x60;: Score &gt;&#x3D; 0.50 - &#x60;LOW&#x60;: Score &gt;&#x3D; 0.20. Matches below &#x60;MEDIUM&#x60; have not been kept since June 2026.  | 
**score** | **float** | The numeric match score between 0 and 1, representing how closely the bank and card transactions match. | 
**card_transaction** | [**TransactionMatchCardTransaction**](TransactionMatchCardTransaction.md) |  | 
**bank_transaction** | [**TransactionMatchBankTransaction**](TransactionMatchBankTransaction.md) |  | 
**reasons** | [**List[TransactionMatchReason]**](TransactionMatchReason.md) | Breakdown of the scoring factors that contributed to the match score. | 
**created_at** | **datetime** | Date and time when this match was created, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.banking.models.transaction_match import TransactionMatch

body = {'_links': {'bankTransaction': {'deprecation': 'standin',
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
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a TransactionMatch from a JSON body as the API sends it (the dict json.loads gives).
transaction_match = TransactionMatch.from_dict(body)
assert transaction_match is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


