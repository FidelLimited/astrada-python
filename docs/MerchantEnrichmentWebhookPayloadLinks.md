# MerchantEnrichmentWebhookPayloadLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**merchant** | [**MerchantEnrichmentWebhookPayloadLinksMerchant**](MerchantEnrichmentWebhookPayloadLinksMerchant.md) |  | 
**merchant_logo** | [**MerchantEnrichmentWebhookPayloadLinksMerchantLogo**](MerchantEnrichmentWebhookPayloadLinksMerchantLogo.md) |  | 
**message** | [**Link**](Link.md) | The enriched transaction message. | 

## Example

```python
from astrada.models.merchant_enrichment_webhook_payload_links import MerchantEnrichmentWebhookPayloadLinks

body = {'merchant': {'href': 'standin', 'title': 'standin'},
        'merchant-logo': {'href': 'standin', 'title': 'standin', 'type': 'standin'},
        'message': {'deprecation': 'standin',
                    'href': 'standin',
                    'hreflang': 'standin',
                    'name': 'standin',
                    'profile': 'standin',
                    'templated': True,
                    'title': 'standin',
                    'type': 'standin'}}
# Read a MerchantEnrichmentWebhookPayloadLinks from a JSON body as the API sends it (the dict json.loads gives).
merchant_enrichment_webhook_payload_links = MerchantEnrichmentWebhookPayloadLinks.from_dict(body)
assert merchant_enrichment_webhook_payload_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(merchant_enrichment_webhook_payload_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


