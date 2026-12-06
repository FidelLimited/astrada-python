# NetworkBulkFeedWebhookPayload

Payload delivered when a network bulk feed changes state (`networkbulkfeed.statechanged`). 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**SelfLinks**](SelfLinks.md) |  | 
**id** | **str** | The unique identifier of this network bulk feed entity. | 
**subaccount_id** | **str** | The unique identifier of the subaccount related to this entity. | 
**network** | **str** (`astrada.NetworkCode`) | The network where the feed belongs. | 
**network_reference** | **str** | The identifier associated with the card network&#39;s bulk enrollment feed. Its format depends on the network. For Amex, the Recipient ID in the format &#39;R{RecipientId}&#39;, such as &#39;R123456&#39;, or the 6-digit Amex corporate ID (CID), such as &#39;014640&#39;. For Mastercard, the Delivery ID, such as &#39;G1234567&#39;; its format is not checked. For Visa-VBDS, the RPIC: four numeric parts joined by underscores, &#39;RegionId_ProcessorId_IssuerId_CompanyId&#39;, such as &#39;1_123_45_6789&#39;. For Visa-VCF, the same RPIC &#39;RegionId_ProcessorId_IssuerId_CompanyId&#39;, such as &#39;1_123_45_6789&#39; (the region segment is ignored), or the 3-segment PIC form &#39;ProcessorId_IssuerId_CompanyId&#39;, such as &#39;123_45_6789&#39;. For Visa, a part that is not all digits is refused with &#x60;400&#x60;, naming the part. Spaces around each part and leading zeros are removed before the reference is stored. For more details on our bulk enrollment process, refer to [this guide](https://docs.astrada.co/docs/network-bulk-enrollment).  | 
**type** | **str** (`astrada.NetworkBulkFeedType`) | The feed&#39;s delivery rail at the time of the transition. &#x60;null&#x60; while a &#x60;VISA&#x60; feed created without a type is still discovering its rail; the &#x60;submitted&#x60; to &#x60;active&#x60; transition carries the rail that confirmed (&#x60;VBDS&#x60; or &#x60;VCF&#x60;). Sent on every delivery since late September 2026; a delivery from before then may not include it, for example when it is resent.  | [optional] 
**old_state** | **str** (`astrada.NetworkBulkFeedState`) | The previous state of the network bulk feed. | 
**new_state** | **str** (`astrada.NetworkBulkFeedState`) | The new state of the network bulk feed. | 
**error_reason** | **str** | A human-readable reason explaining why the bulk feed failed. Only present when &#x60;newState&#x60; is &#x60;failed&#x60;; absent or &#x60;null&#x60; for all other state transitions.  &gt; **Note**: Currently only applicable to VISA bulk feeds.  | [optional] 
**expected_card_count** | **int** | The expected number of cards that will be enrolled under this bulk feed, as provided at creation time. Only present when the feed was created with this field.  | [optional] 
**created_at** | **datetime** | Date and time when the resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when the resource was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.network_bulk_feed_webhook_payload import NetworkBulkFeedWebhookPayload

body = {'_links': {'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'createdAt': '2026-01-15T10:00:00Z',
        'errorReason': 'standin',
        'expectedCardCount': 1,
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'network': 'AMEX',
        'networkReference': 'G1234567',
        'newState': 'submitted',
        'oldState': 'submitted',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'type': 'GL',
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a NetworkBulkFeedWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_feed_webhook_payload = NetworkBulkFeedWebhookPayload.from_dict(body)
assert network_bulk_feed_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_feed_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


