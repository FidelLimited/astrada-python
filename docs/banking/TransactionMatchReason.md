# TransactionMatchReason

One scoring factor of a match and what it added to the score. `cardValue` and `bankValue` are the values compared, from the card transaction and from the bank transaction.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**type** | **str** (`astrada.TransactionMatchReasonType`) | The matching factor type. | [optional] 
**score** | **float** | The individual score for this factor. | [optional] 
**card_value** | [**TransactionMatchReasonValue**](TransactionMatchReasonValue.md) |  | [optional] 
**bank_value** | [**TransactionMatchReasonValue**](TransactionMatchReasonValue.md) |  | [optional] 
**diff** | **float** | The numeric difference between the card and bank values. | [optional] 
**message** | **str** | Human-readable explanation of the score for this factor. | [optional] 

## Example

```python
from astrada.banking.models.transaction_match_reason import TransactionMatchReason

body = {'bankValue': 'standin',
        'cardValue': 'standin',
        'diff': 1.0,
        'message': 'standin',
        'score': 1.0,
        'type': 'Amount'}
# Read a TransactionMatchReason from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_reason = TransactionMatchReason.from_dict(body)
assert transaction_match_reason is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_reason.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


