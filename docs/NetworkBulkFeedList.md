# NetworkBulkFeedList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**OffsetPageLinks**](OffsetPageLinks.md) |  | 
**embedded** | [**NetworkBulkFeedListEmbedded**](NetworkBulkFeedListEmbedded.md) |  | 
**total_items** | **int** | Total number of network bulk feeds | 

## Example

```python
from astrada.models.network_bulk_feed_list import NetworkBulkFeedList

body = {'_embedded': {'networkBulkFeeds': [{'_links': {'self': {'deprecation': 'standin',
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
                                            'updatedAt': '2026-01-15T10:00:00Z'}]},
        '_links': {'first': {'deprecation': 'standin',
                             'href': 'standin',
                             'hreflang': 'standin',
                             'name': 'standin',
                             'profile': 'standin',
                             'templated': True,
                             'title': 'standin',
                             'type': 'standin'},
                   'last': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'},
                   'next': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'},
                   'prev': {'deprecation': 'standin',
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
                            'type': 'standin'}},
        'totalItems': 1}
# Read a NetworkBulkFeedList from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_feed_list = NetworkBulkFeedList.from_dict(body)
assert network_bulk_feed_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_feed_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


