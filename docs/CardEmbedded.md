# CardEmbedded

Related resources inlined on request with the `expand` query parameter (`?expand=cardholder`). The `cardholder` key is present only when it was requested and the cardholder exists; its body is identical to the one served by `GET /cards/{cardId}/cardholder`. Absent entirely when `expand` is not sent. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**cardholder** | [**Cardholder**](Cardholder.md) |  | [optional] 

## Example

```python
from astrada.models.card_embedded import CardEmbedded

body = {'cardholder': {'_links': {'self': {'deprecation': 'standin',
                                           'href': 'standin',
                                           'hreflang': 'standin',
                                           'name': 'standin',
                                           'profile': 'standin',
                                           'templated': True,
                                           'title': 'standin',
                                           'type': 'standin'}},
                       'corporate': {'alternativeEmployeeId': 'standin',
                                     'employeeId': 'standin',
                                     'id': 'standin',
                                     'legalEntity': {'id': 'x', 'name': 'x'},
                                     'networkToken': 'x'},
                       'createdAt': '2026-01-15T10:00:00Z',
                       'email': 'someone@example.com',
                       'firstName': 'standin',
                       'lastName': 'standin',
                       'postalCode': 'standin',
                       'updatedAt': '2026-01-15T10:00:00Z'}}
# Read a CardEmbedded from a JSON body as the API sends it (the dict json.loads gives).
card_embedded = CardEmbedded.from_dict(body)
assert card_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


