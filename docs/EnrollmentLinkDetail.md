# EnrollmentLinkDetail


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**SelfLinks**](SelfLinks.md) |  | 
**id** | **str** | The link&#39;s identifier. | 
**kind** | **str** (`astrada.EnrollmentLinkKind`) | - &#x60;cardholder&#x60;: a personal link for one employee. It allows up to 5 session starts and   is used up by the first session that completes something. - &#x60;team&#x60;: a link to share with a team. Every session start counts as a use, up to   &#x60;maxUses&#x60;.  | 
**subaccount_id** | **str** | The subaccount that cards and banks connected through the link join. | 
**starting_point** | **str** (`astrada.EnrollmentLinkStartingPoint`) | - &#x60;card&#x60;: a person enrolls their own card. Links made before the field existed read as   &#x60;card&#x60;. - &#x60;bank-setup&#x60;: an admin connects the company&#39;s bank. - &#x60;card-and-bank&#x60;: an admin connects a company card and its bank.  | 
**bank_country_code** | **str** | The bank country given when a &#x60;bank-setup&#x60; link was created. Absent when none was given. | [optional] 
**state** | **str** (`astrada.EnrollmentLinkState`) | - &#x60;active&#x60;: sessions can start. - &#x60;used&#x60;: a personal link whose session completed something. - &#x60;revoked&#x60;: revoked with &#x60;POST /enrollment-links/{linkId}/revoke&#x60; or by deleting its   subaccount. Team links revoked by the former five-active-link limit on   &#x60;POST /subaccounts/{subaccountId}/team-link&#x60; stay revoked. - &#x60;expired&#x60;: an active link past &#x60;expiresAt&#x60;.  | 
**expires_at** | **datetime** | After this time no session starts from the link. | 
**max_uses** | **int** | 1 on a personal link. On a team link, the session starts it allows. | 
**uses** | **int** | On a team link, the sessions started so far. On a personal link, 1 once it is used, otherwise 0. | 
**starts** | **int** | The sessions started from the link so far. | 
**customer_reference_id** | **str** | The reference given when the link was created. Absent when none was given. | [optional] 
**platform_name** | **str** | The platform name given when the link was created. Absent when none was given. The hosted page ignores it once the account has a brand profile.  | [optional] 
**organization_name** | **str** | The organization name given when the link was created. Absent when none was given. | [optional] 
**return_url** | **str** | The return address given when the link was created. Absent when none was given.  | [optional] 
**created_by** | [**EnrollmentLinkCreatedBy**](EnrollmentLinkCreatedBy.md) |  | 
**created_at** | **datetime** |  | 
**updated_at** | **datetime** |  | 
**used_at** | **datetime** | When a personal link was used up. | [optional] 
**revoked_at** | **datetime** | When the link was revoked. | [optional] 
**sessions** | [**List[EnrollmentLinkSession]**](EnrollmentLinkSession.md) | The sessions started from the link, oldest first. | 

## Example

```python
from astrada.models.enrollment_link_detail import EnrollmentLinkDetail

body = {'_links': {'self': {'deprecation': 'standin',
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
        'uses': 1,
        'sessions': [{'completedAt': '2026-01-15T10:00:00Z',
                      'expiresAt': '2026-01-15T10:00:00Z',
                      'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                      'outcome': {'bankLinkIds': ['x'],
                                  'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                                  'subscriptionIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                                  'summary': {}},
                      'startedAt': '2026-01-15T10:00:00Z',
                      'state': 'open'}]}
# Read a EnrollmentLinkDetail from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_detail = EnrollmentLinkDetail.from_dict(body)
assert enrollment_link_detail is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_detail.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


