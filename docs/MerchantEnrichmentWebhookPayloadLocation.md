# MerchantEnrichmentWebhookPayloadLocation


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**address** | **str** |  | 
**city** | **str** |  | 
**state** | **str** |  | 
**country** | **str** | The provider&#39;s country, or the acceptor&#39;s when the provider gave none. | [optional] 
**postal_code** | **str** |  | 
**phone_number** | **str** |  | 

## Example

```python
from astrada.models.merchant_enrichment_webhook_payload_location import MerchantEnrichmentWebhookPayloadLocation

body = {'address': 'standin',
        'city': 'standin',
        'country': 'standin',
        'phoneNumber': 'standin',
        'postalCode': 'standin',
        'state': 'standin'}
# Read a MerchantEnrichmentWebhookPayloadLocation from a JSON body as the API sends it (the dict json.loads gives).
merchant_enrichment_webhook_payload_location = MerchantEnrichmentWebhookPayloadLocation.from_dict(body)
assert merchant_enrichment_webhook_payload_location is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(merchant_enrichment_webhook_payload_location.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


