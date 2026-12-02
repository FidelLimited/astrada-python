# WebhookCreateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**url** | **str** |  | 
**description** | **str** |  | [optional] 
**event_types** | **List[str]** (items: `astrada.EventType`) |  | 
**subaccount_id** | **str** |  | 
**enabled** | **bool** |  | [optional] [default to True]

## Example

```python
from astrada.models.webhook_create_params import WebhookCreateParams

body = {'description': 'standin',
        'enabled': True,
        'eventTypes': ['cardsubscription.created'],
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'url': 'https://example.com/path'}
# Read a WebhookCreateParams from a JSON body as the API sends it (the dict json.loads gives).
webhook_create_params = WebhookCreateParams.from_dict(body)
assert webhook_create_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(webhook_create_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


