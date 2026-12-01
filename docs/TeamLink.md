# TeamLink


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The link&#39;s identifier. | 
**url** | **str** | The link to share. Its secret follows &#x60;#&#x60;, and only this response returns it. | 
**expires_at** | **datetime** | After this time no session starts from the link. | 
**max_uses** | **int** | The session starts the link allows. | 

## Example

```python
from astrada.models.team_link import TeamLink

body = {'expiresAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'maxUses': 1,
        'url': 'https://example.com/path'}
# Read a TeamLink from a JSON body as the API sends it (the dict json.loads gives).
team_link = TeamLink.from_dict(body)
assert team_link is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(team_link.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


