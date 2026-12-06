# TransactionMatchCreatedWebhookPayload

Body of `transaction.match.created`, sent when a bank transaction is matched to a card transaction.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**match_id** | **str** | The match id, the &#x60;id&#x60; of &#x60;GET /transaction-matches/{subaccountId}/{matchId}&#x60;. | 
**confidence** | **str** (`astrada.TransactionMatchConfidence`) |  | 
**score** | **float** |  | 
**card_transaction** | [**TransactionMatchCreatedWebhookPayloadCardTransaction**](TransactionMatchCreatedWebhookPayloadCardTransaction.md) |  | 
**reasons** | [**List[TransactionMatchReason]**](TransactionMatchReason.md) |  | 
**matches** | [**List[TransactionMatchCreatedWebhookPayloadMatch]**](TransactionMatchCreatedWebhookPayloadMatch.md) | The matched bank transaction. One entry today. | 

## Example

```python
from astrada.models.transaction_match_created_webhook_payload import TransactionMatchCreatedWebhookPayload

body = {'cardTransaction': {'amount': 1.0,
                            'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                            'currency': 'standin',
                            'date': 'standin',
                            'descriptor': 'standin',
                            'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                            'source': 'Card'},
        'confidence': 'HIGH',
        'matchId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'matches': [{'amount': 1.0,
                     'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                     'bankAccountName': 'standin',
                     'currency': 'standin',
                     'date': '2026-01-15',
                     'description': 'standin',
                     'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                     'source': 'Plaid'}],
        'reasons': [{'bankValue': 'standin',
                     'cardValue': 'standin',
                     'diff': 1.0,
                     'message': 'standin',
                     'score': 1.0,
                     'type': 'Amount'}],
        'score': 1.0}
# Read a TransactionMatchCreatedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
transaction_match_created_webhook_payload = TransactionMatchCreatedWebhookPayload.from_dict(body)
assert transaction_match_created_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_match_created_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


