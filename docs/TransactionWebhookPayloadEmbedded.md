# TransactionWebhookPayloadEmbedded


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**messages** | [**List[TransactionWebhookPayloadMessage]**](TransactionWebhookPayloadMessage.md) |  | [optional] 

## Example

```python
from astrada.models.transaction_webhook_payload_embedded import TransactionWebhookPayloadEmbedded

body = {'messages': [{'_embedded': {'providerAttributes': {}},
                      '_links': {'self': {'deprecation': 'standin',
                                          'href': 'standin',
                                          'hreflang': 'standin',
                                          'name': 'standin',
                                          'profile': 'standin',
                                          'templated': True,
                                          'title': 'standin',
                                          'type': 'standin'}},
                      'approvalCode': 'standin',
                      'bankData': {'bankTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                   'personalFinanceCategory': {'detailed': 'standin',
                                                               'primary': 'standin'},
                                   'provider': 'plaid'},
                      'cardholderBillingAmount': 1.0,
                      'cardholderBillingCurrency': 'standin',
                      'dateTime': '2026-01-15T10:00:00Z',
                      'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                      'messageType': 'AUTH_ADVC',
                      'network': 'VISA',
                      'result': 'APPROVED',
                      'superseded': True,
                      'traceId': '000123456789',
                      'transactionAmount': 1.0,
                      'transactionCurrency': 'standin',
                      'transactionReference': 'standin'}]}
# Read a TransactionWebhookPayloadEmbedded from a JSON body as the API sends it (the dict json.loads gives).
transaction_webhook_payload_embedded = TransactionWebhookPayloadEmbedded.from_dict(body)
assert transaction_webhook_payload_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_webhook_payload_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


