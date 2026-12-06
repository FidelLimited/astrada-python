# MerchantEnrichmentWebhookPayloadLinksMerchantLogo


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**href** | **str** | The logo URL, or &#x60;null&#x60;. | 
**title** | **str** |  | 
**type** | **str** | The logo&#39;s media type, such as &#x60;image/png&#x60;, or &#x60;null&#x60;. | 

## Example

```python
from astrada.models.merchant_enrichment_webhook_payload_links_merchant_logo import MerchantEnrichmentWebhookPayloadLinksMerchantLogo

body = {'href': 'standin', 'title': 'standin', 'type': 'standin'}
# Read a MerchantEnrichmentWebhookPayloadLinksMerchantLogo from a JSON body as the API sends it (the dict json.loads gives).
merchant_enrichment_webhook_payload_links_merchant_logo = MerchantEnrichmentWebhookPayloadLinksMerchantLogo.from_dict(body)
assert merchant_enrichment_webhook_payload_links_merchant_logo is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(merchant_enrichment_webhook_payload_links_merchant_logo.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


