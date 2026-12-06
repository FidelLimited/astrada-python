# TransactionMatchCreatedWebhookPayloadCardTransaction


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The card transaction id. | 
**card_id** | **str** |  | 
**var_date** | **str** | The card transaction date (YYYY-MM-DD), or an empty string when unknown. | 
**amount** | **float** | The amount, &#x60;0&#x60; when unknown. | 
**currency** | **str** | ISO 4217 alpha-3 currency code, or an empty string when unknown. | 
**descriptor** | **str** | The merchant name on the card transaction, or an empty string when unknown. | 
**source** | **str** |  | 

## Example

```python
from astrada.models.transaction_match_created_webhook_payload_card_transaction import TransactionMatchCreatedWebhookPayloadCardTransaction

body = {'amount': 1.0,
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'currency': 'standin',
        'date': 'standin',
        'descriptor': 'standin',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'source': 'Card'}
# Read a TransactionMatchCreatedWebhookPayloadCardTransaction from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_created_webhook_payload_card_transaction = TransactionMatchCreatedWebhookPayloadCardTransaction.from_dict(body)
assert transaction_match_created_webhook_payload_card_transaction is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_created_webhook_payload_card_transaction.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


