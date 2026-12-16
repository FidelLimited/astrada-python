# SubaccountLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) |  | 
**team_link** | [**Link**](Link.md) | Only on &#x60;GET /subaccounts/{subaccountId}&#x60;: &#x60;POST /subaccounts/{subaccountId}/team-link&#x60;, which creates a team link for the subaccount, the \&quot;Invite your team\&quot; action. Present when enrollment links are enabled for the account, the token holds &#x60;card-subscriptions:create&#x60;, &#x60;card-subscriptions:write&#x60; or &#x60;subaccounts:write&#x60;, and the subaccount&#39;s card enrollment is on (its &#x60;enrollmentPolicy.cardEnrollment&#x60; is not &#x60;false&#x60;). Never offered to an enrollment link session&#39;s token. If the check cannot be made, the link is left out and the read still succeeds.  | [optional] 

## Example

```python
from astrada.models.subaccount_links import SubaccountLinks

body = {'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'team-link': {'deprecation': 'standin',
                      'href': 'standin',
                      'hreflang': 'standin',
                      'name': 'standin',
                      'profile': 'standin',
                      'templated': True,
                      'title': 'standin',
                      'type': 'standin'}}
# Read a SubaccountLinks from a JSON body as the API sends it (the dict json.loads gives).
subaccount_links = SubaccountLinks.from_dict(body)
assert subaccount_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


