# TransactionMessageBankData

Bank-side provenance, present only on bank-sourced messages (null otherwise). Deliberately slim; the bank's merchant string, dates and amounts map into the canonical fields above; `bankTransactionId` is the stable join key back to the bank feed. It equals `banktransaction.created.id` and `transaction.match.created.matches[].id`, and resolves via `GET /bank-transactions/{id}` for the full bank record.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**provider** | **str** (`astrada.TransactionMessageBankDataProvider`) | Open banking provider that observed the bank transaction. &#x60;mastercard-open-finance&#x60; appears once the Mastercard rail is enabled for the subaccount; the payload shape is identical across providers. | 
**bank_transaction_id** | **str** | The bank transaction entity id; the canonical, lifecycle-stable join key across every bank-data surface. | 
**personal_finance_category** | [**TransactionMessageBankDataPersonalFinanceCategory**](TransactionMessageBankDataPersonalFinanceCategory.md) |  | [optional] 

## Example

```python
from astrada.models.transaction_message_bank_data import TransactionMessageBankData

body = {'bankTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'personalFinanceCategory': {'detailed': 'standin', 'primary': 'standin'},
        'provider': 'plaid'}
# Read a TransactionMessageBankData from a JSON body as the API sends it (the dict json.loads gives).
transaction_message_bank_data = TransactionMessageBankData.from_dict(body)
assert transaction_message_bank_data is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_message_bank_data.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


