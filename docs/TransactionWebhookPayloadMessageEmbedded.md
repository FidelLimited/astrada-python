# TransactionWebhookPayloadMessageEmbedded

Present only when the message has provider attributes.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**provider_attributes** | **object** | The message&#39;s provider attributes, as &#x60;GET /provider-attributes/{id}&#x60; serves them. | [optional] 

## Example

```python
from astrada.models.transaction_webhook_payload_message_embedded import TransactionWebhookPayloadMessageEmbedded

body = {'providerAttributes': {}}
# Read a TransactionWebhookPayloadMessageEmbedded from a JSON body as the API sends it (the dict json.loads gives).
transaction_webhook_payload_message_embedded = TransactionWebhookPayloadMessageEmbedded.from_dict(body)
assert transaction_webhook_payload_message_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_webhook_payload_message_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


