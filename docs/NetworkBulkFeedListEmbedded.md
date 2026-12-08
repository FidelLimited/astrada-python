# NetworkBulkFeedListEmbedded

The `_embedded` object of a list response, as the API sends it. The list methods (`list`, `list_all`) unwrap it: their `Page.items` holds what it lists. Kept so code that imports it keeps working.


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**network_bulk_feeds** | [**List[NetworkBulkFeeds]**](NetworkBulkFeeds.md) |  | 

## Example

```python
from astrada.models.network_bulk_feed_list_embedded import NetworkBulkFeedListEmbedded

body = {'networkBulkFeeds': [{'_links': {'self': {'deprecation': 'standin',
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
                              'panFormat': 'encrypted',
                              'state': 'submitted',
                              'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                              'transactionStartDate': '2026-01-15',
                              'type': 'GL',
                              'updatedAt': '2026-01-15T10:00:00Z'}]}
# Read a NetworkBulkFeedListEmbedded from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_feed_list_embedded = NetworkBulkFeedListEmbedded.from_dict(body)
assert network_bulk_feed_list_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_feed_list_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


