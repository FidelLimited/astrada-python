# CardholderWebhookPayloadLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) | The cardholder, &#x60;/cards/{cardId}/cardholder&#x60;. | 
**card** | [**Link**](Link.md) |  | 

## Example

```python
from astrada.models.cardholder_webhook_payload_links import CardholderWebhookPayloadLinks

body = {'card': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'}}
# Read a CardholderWebhookPayloadLinks from a JSON body as the API sends it (the dict json.loads gives).
cardholder_webhook_payload_links = CardholderWebhookPayloadLinks.from_dict(body)
assert cardholder_webhook_payload_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(cardholder_webhook_payload_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


