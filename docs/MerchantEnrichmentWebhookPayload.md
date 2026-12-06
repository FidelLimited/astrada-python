# MerchantEnrichmentWebhookPayload

Body of `enrichment.merchant.created`, sent when a transaction message is enriched with merchant data.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**MerchantEnrichmentWebhookPayloadLinks**](MerchantEnrichmentWebhookPayloadLinks.md) |  | 
**id** | **str** | The enrichment id. | 
**created_at** | **datetime** |  | 
**merchant** | [**MerchantEnrichmentWebhookPayloadMerchant**](MerchantEnrichmentWebhookPayloadMerchant.md) |  | 
**location** | [**MerchantEnrichmentWebhookPayloadLocation**](MerchantEnrichmentWebhookPayloadLocation.md) |  | 

## Example

```python
from astrada.models.merchant_enrichment_webhook_payload import MerchantEnrichmentWebhookPayload

body = {'_links': {'merchant': {'href': 'standin', 'title': 'standin'},
                   'merchant-logo': {'href': 'standin', 'title': 'standin', 'type': 'standin'},
                   'message': {'deprecation': 'standin',
                               'href': 'standin',
                               'hreflang': 'standin',
                               'name': 'standin',
                               'profile': 'standin',
                               'templated': True,
                               'title': 'standin',
                               'type': 'standin'}},
        'createdAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'location': {'address': 'standin',
                     'city': 'standin',
                     'country': 'standin',
                     'phoneNumber': 'standin',
                     'postalCode': 'standin',
                     'state': 'standin'},
        'merchant': {'category': 'standin', 'name': 'standin'}}
# Read a MerchantEnrichmentWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
merchant_enrichment_webhook_payload = MerchantEnrichmentWebhookPayload.from_dict(body)
assert merchant_enrichment_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(merchant_enrichment_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


