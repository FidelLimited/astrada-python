# WebhookCreateResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**SelfLinks**](SelfLinks.md) |  | 
**id** | **str** |  | 
**url** | **str** |  | 
**description** | **str** |  | 
**event_types** | **List[str]** (items: `astrada.EventType`) |  | 
**subaccount_id** | **str** |  | 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when this resource was last updated, in UTC, following ISO 8601 format. | 
**enabled** | **bool** |  | [optional] [default to True]
**secret** | **str** | Only returned on Webhook creation | 

## Example

```python
from astrada.models.webhook_create_result import WebhookCreateResult

body = {'_links': {'self': {'deprecation': 'standin',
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
        'url': 'https://example.com/path',
        'secret': 'standin'}
# Read a WebhookCreateResult from a JSON body as the API sends it (the dict json.loads gives).
webhook_create_result = WebhookCreateResult.from_dict(body)
assert webhook_create_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(webhook_create_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


