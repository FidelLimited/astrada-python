# MerchantEnrichmentWebhookPayloadLinksMerchant


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**href** | **str** | The merchant&#39;s website, or &#x60;null&#x60;. | 
**title** | **str** | The merchant name, or &#x60;null&#x60;. | 

## Example

```python
from astrada.models.merchant_enrichment_webhook_payload_links_merchant import MerchantEnrichmentWebhookPayloadLinksMerchant

body = {'href': 'standin', 'title': 'standin'}
# Read a MerchantEnrichmentWebhookPayloadLinksMerchant from a JSON body as the API sends it (the dict json.loads gives).
merchant_enrichment_webhook_payload_links_merchant = MerchantEnrichmentWebhookPayloadLinksMerchant.from_dict(body)
assert merchant_enrichment_webhook_payload_links_merchant is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(merchant_enrichment_webhook_payload_links_merchant.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


