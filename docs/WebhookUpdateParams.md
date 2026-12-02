# WebhookUpdateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**url** | **str** |  | [optional] 
**description** | **str** |  | [optional] 
**event_types** | **List[str]** (items: `astrada.EventType`) |  | [optional] 
**enabled** | **bool** |  | [optional] 

## Example

```python
from astrada.models.webhook_update_params import WebhookUpdateParams

body = {'description': 'standin',
        'enabled': True,
        'eventTypes': ['cardsubscription.created'],
        'url': 'https://example.com/path'}
# Read a WebhookUpdateParams from a JSON body as the API sends it (the dict json.loads gives).
webhook_update_params = WebhookUpdateParams.from_dict(body)
assert webhook_update_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(webhook_update_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


