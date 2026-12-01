# NetworkBulkEnrollmentLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**network_bulk_feed** | [**Link**](Link.md) | The network bulk feed registered against this enrollment (&#x60;/network-bulk-feeds/{networkBulkFeedId}&#x60;). Present once &#x60;state&#x60; is &#x60;feed-created&#x60;, absent before that.  | [optional] 

## Example

```python
from astrada.models.network_bulk_enrollment_links import NetworkBulkEnrollmentLinks

body = {'networkBulkFeed': {'deprecation': 'standin',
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
# Read a NetworkBulkEnrollmentLinks from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_enrollment_links = NetworkBulkEnrollmentLinks.from_dict(body)
assert network_bulk_enrollment_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_enrollment_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


