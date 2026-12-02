# TransactionMatchBankTransaction

Summary of the matched bank transaction.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_date** | **str** | The transaction date. | [optional] 
**amount** | **float** | The transaction amount. A decimal amount in the currency&#39;s main unit (for example &#x60;45.00&#x60; USD), not cents. | [optional] 
**currency** | **str** | The transaction currency. | [optional] 
**description** | **str** | The transaction description. | [optional] 
**merchant_name** | **str** | The merchant name. | [optional] 

## Example

```python
from astrada.banking.models.transaction_match_bank_transaction import TransactionMatchBankTransaction

body = {'amount': 1.0,
        'currency': 'standin',
        'date': 'standin',
        'description': 'standin',
        'merchantName': 'standin'}
# Read a TransactionMatchBankTransaction from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_bank_transaction = TransactionMatchBankTransaction.from_dict(body)
assert transaction_match_bank_transaction is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_bank_transaction.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


