# BankTransactionCreatedWebhookPayload

Body of `banktransaction.created`, sent when a posted bank transaction is synced from a linked account.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank transaction id, the join key across the bank-data events and &#x60;GET /bank-transactions/{subaccountId}/{id}&#x60;. | 
**bank_account_id** | **str** | The bank account the transaction belongs to. | [optional] 
**bank_account_name** | **str** | The bank account&#39;s name, or &#x60;null&#x60;. | 
**var_date** | **date** | The booking date (YYYY-MM-DD). | 
**amount** | **float** | The amount, always positive. The direction is in &#x60;transactionType&#x60;. | 
**currency** | **str** | ISO 4217 alpha-3 currency code. | 
**description** | **str** | The bank&#39;s description of the transaction. | 
**merchant_name** | **str** |  | 
**category** | **str** | The primary category, or &#x60;null&#x60;. | 
**pending** | **bool** | Always &#x60;false&#x60;; pending bank transactions are not sent. | 
**transaction_type** | **str** (`astrada.BankTransactionType`) |  | 

## Example

```python
from astrada.models.bank_transaction_created_webhook_payload import BankTransactionCreatedWebhookPayload

body = {'amount': 1.0,
        'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'bankAccountName': 'standin',
        'category': 'standin',
        'currency': 'standin',
        'date': '2026-01-15',
        'description': 'standin',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'merchantName': 'standin',
        'pending': True,
        'transactionType': 'debit'}
# Read a BankTransactionCreatedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_created_webhook_payload = BankTransactionCreatedWebhookPayload.from_dict(body)
assert bank_transaction_created_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_created_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


