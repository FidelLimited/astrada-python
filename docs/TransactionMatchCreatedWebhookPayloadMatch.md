# TransactionMatchCreatedWebhookPayloadMatch


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The bank transaction id, as in &#x60;banktransaction.created&#x60;. | 
**bank_account_id** | **str** |  | 
**bank_account_name** | **str** |  | 
**var_date** | **date** |  | 
**amount** | **float** |  | 
**currency** | **str** |  | 
**source** | **str** (`astrada.TransactionMatchSource`) | The bank data provider the transaction came from. | 
**description** | **str** | The bank&#39;s description, or an empty string. | 

## Example

```python
from astrada.models.transaction_match_created_webhook_payload_match import TransactionMatchCreatedWebhookPayloadMatch

body = {'amount': 1.0,
        'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'bankAccountName': 'standin',
        'currency': 'standin',
        'date': '2026-01-15',
        'description': 'standin',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'source': 'Plaid'}
# Read a TransactionMatchCreatedWebhookPayloadMatch from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_created_webhook_payload_match = TransactionMatchCreatedWebhookPayloadMatch.from_dict(body)
assert transaction_match_created_webhook_payload_match is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_created_webhook_payload_match.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


