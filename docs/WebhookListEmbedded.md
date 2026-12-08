# WebhookListEmbedded

The `_embedded` object of a list response, as the API sends it. The list methods (`list`, `list_all`) unwrap it: their `Page.items` holds what it lists. Kept so code that imports it keeps working.


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[Webhook]**](Webhook.md) |  | [optional] 

## Example

```python
from astrada.models.webhook_list_embedded import WebhookListEmbedded

body = {'items': [{'_links': {'self': {'deprecation': 'standin',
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
                   'url': 'https://example.com/path'}]}
# Read a WebhookListEmbedded from a JSON body as the API sends it (the dict json.loads gives).
webhook_list_embedded = WebhookListEmbedded.from_dict(body)
assert webhook_list_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(webhook_list_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


