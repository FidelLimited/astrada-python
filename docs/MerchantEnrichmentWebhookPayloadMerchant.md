# MerchantEnrichmentWebhookPayloadMerchant


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** | The merchant name. Absent when the provider gave none. | [optional] 
**category** | **str** |  | 

## Example

```python
from astrada.models.merchant_enrichment_webhook_payload_merchant import MerchantEnrichmentWebhookPayloadMerchant

body = {'category': 'standin', 'name': 'standin'}
# Read a MerchantEnrichmentWebhookPayloadMerchant from a JSON body as the API sends it (the dict json.loads gives).
merchant_enrichment_webhook_payload_merchant = MerchantEnrichmentWebhookPayloadMerchant.from_dict(body)
assert merchant_enrichment_webhook_payload_merchant is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(merchant_enrichment_webhook_payload_merchant.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


