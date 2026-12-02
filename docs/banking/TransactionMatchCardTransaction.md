# TransactionMatchCardTransaction

Summary of the matched card transaction.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_id** | **str** | The card identifier associated with the matched card transaction. | [optional] 
**var_date** | **str** | The transaction date. | [optional] 
**amount** | **float** | The transaction amount. A decimal amount in the currency&#39;s main unit (for example &#x60;45.00&#x60; USD), not cents. | [optional] 
**currency** | **str** | The transaction currency. | [optional] 
**descriptor** | **str** | The merchant descriptor. | [optional] 

## Example

```python
from astrada.banking.models.transaction_match_card_transaction import TransactionMatchCardTransaction

body = {'amount': 1.0,
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'currency': 'standin',
        'date': 'standin',
        'descriptor': 'standin'}
# Read a TransactionMatchCardTransaction from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_card_transaction = TransactionMatchCardTransaction.from_dict(body)
assert transaction_match_card_transaction is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_card_transaction.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


