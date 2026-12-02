# EnrollmentLinkCreatedBy


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**via** | **str** (`astrada.EnrollmentLinkCreatedVia`) | - &#x60;api&#x60;: &#x60;POST /enrollment-links&#x60; with &#x60;subaccounts:write&#x60;. - &#x60;staff&#x60;: &#x60;POST /enrollment-links&#x60; with Astrada&#39;s &#x60;accounts:write&#x60;. - &#x60;sdk&#x60;: &#x60;POST /subaccounts/{subaccountId}/team-link&#x60;, the route for the SDK&#39;s   \&quot;Invite your team\&quot; ending.  | 
**client_id** | **str** | The client ID of the credential that created the link, when known. | [optional] 

## Example

```python
from astrada.models.enrollment_link_created_by import EnrollmentLinkCreatedBy

body = {'clientId': 'standin', 'via': 'api'}
# Read a EnrollmentLinkCreatedBy from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_created_by = EnrollmentLinkCreatedBy.from_dict(body)
assert enrollment_link_created_by is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_created_by.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


