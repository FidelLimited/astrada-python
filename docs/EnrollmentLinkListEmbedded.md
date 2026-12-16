# EnrollmentLinkListEmbedded

The `_embedded` object of a list response, as the API sends it. The list methods (`list`, `list_all`) unwrap it: their `Page.items` holds what it lists. Kept so code that imports it keeps working.


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**enrollment_links** | [**List[EnrollmentLink]**](EnrollmentLink.md) |  | 

## Example

```python
from astrada.models.enrollment_link_list_embedded import EnrollmentLinkListEmbedded

body = {'enrollmentLinks': [{'_links': {'self': {'deprecation': 'standin',
                                                 'href': 'standin',
                                                 'hreflang': 'standin',
                                                 'name': 'standin',
                                                 'profile': 'standin',
                                                 'templated': True,
                                                 'title': 'standin',
                                                 'type': 'standin'}},
                             'bankCountryCode': 'x',
                             'createdAt': '2026-01-15T10:00:00Z',
                             'createdBy': {'clientId': 'standin', 'via': 'api'},
                             'customerReferenceId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                             'expiresAt': '2026-01-15T10:00:00Z',
                             'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                             'kind': 'cardholder',
                             'maxUses': 1,
                             'organizationName': 'standin',
                             'platformName': 'standin',
                             'returnUrl': 'https://example.com/path',
                             'revokedAt': '2026-01-15T10:00:00Z',
                             'startingPoint': 'card',
                             'starts': 1,
                             'state': 'active',
                             'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                             'updatedAt': '2026-01-15T10:00:00Z',
                             'usedAt': '2026-01-15T10:00:00Z',
                             'uses': 1}]}
# Read a EnrollmentLinkListEmbedded from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_list_embedded = EnrollmentLinkListEmbedded.from_dict(body)
assert enrollment_link_list_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_list_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


