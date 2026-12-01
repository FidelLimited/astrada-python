# TransactionMessageBankDataPersonalFinanceCategory

Provider categorization of the bank transaction; the one bank-only datum with no card-side equivalent.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**primary** | **str** | Primary category (e.g. FOOD_AND_DRINK). | [optional] 
**detailed** | **str** | Detailed category (e.g. FOOD_AND_DRINK_RESTAURANT). | [optional] 

## Example

```python
from astrada.models.transaction_message_bank_data_personal_finance_category import TransactionMessageBankDataPersonalFinanceCategory

body = {'detailed': 'standin', 'primary': 'standin'}
# Read a TransactionMessageBankDataPersonalFinanceCategory from a JSON body as the API sends it (the dict json.loads gives).
transaction_message_bank_data_personal_finance_category = TransactionMessageBankDataPersonalFinanceCategory.from_dict(body)
assert transaction_message_bank_data_personal_finance_category is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_message_bank_data_personal_finance_category.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


