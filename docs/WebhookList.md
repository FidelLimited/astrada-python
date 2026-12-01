# WebhookList

Astrada's Webhook resources.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**WebhookListLinks**](WebhookListLinks.md) |  | 
**embedded** | [**WebhookListEmbedded**](WebhookListEmbedded.md) |  | 

## Example

```python
from astrada.models.webhook_list import WebhookList

body = {'_embedded': {'items': [{'_links': {'self': {'deprecation': 'standin',
                                                     'href': 'standin',
                                                     'hreflang': 'standin',
                                                     'name': 'standin',
                                                     'profile': 'standin',
                                                     'templated': True,
                                                     'title': 'standin',
                                                     'type': 'standin'}},
                                 'createdAt': '2026-01-15T10:00:00Z',
                                 'description': 'standin',
                                 'enabled': True,
                                 'eventTypes': ['cardsubscription.created'],
                                 'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                 'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                 'updatedAt': '2026-01-15T10:00:00Z',
                                 'url': 'https://example.com/path'}]},
        '_links': {'next': {'deprecation': 'standin',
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
                            'type': 'standin'}}}
# Read a WebhookList from a JSON body as the API sends it (the dict json.loads gives).
webhook_list = WebhookList.from_dict(body)
assert webhook_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(webhook_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


