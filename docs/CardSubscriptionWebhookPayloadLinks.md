# CardSubscriptionWebhookPayloadLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**card** | [**Link**](Link.md) |  | 
**network_bulk_feed** | [**Link**](Link.md) | Present when &#x60;networkBulkFeedId&#x60; is not null. | [optional] 
**bank_account** | [**Link**](Link.md) | Present when &#x60;bankAccountId&#x60; is not null. | [optional] 

## Example

```python
from astrada.models.card_subscription_webhook_payload_links import CardSubscriptionWebhookPayloadLinks

body = {'bankAccount': {'deprecation': 'standin',
                        'href': 'standin',
                        'hreflang': 'standin',
                        'name': 'standin',
                        'profile': 'standin',
                        'templated': True,
                        'title': 'standin',
                        'type': 'standin'},
        'card': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'networkBulkFeed': {'deprecation': 'standin',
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
# Read a CardSubscriptionWebhookPayloadLinks from a JSON body as the API sends it (the dict json.loads gives).
card_subscription_webhook_payload_links = CardSubscriptionWebhookPayloadLinks.from_dict(body)
assert card_subscription_webhook_payload_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_subscription_webhook_payload_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


