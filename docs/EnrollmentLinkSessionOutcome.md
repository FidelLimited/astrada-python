# EnrollmentLinkSessionOutcome

What the hosted page reported when the session completed. A session completes something when it reports at least one id.  The ids are as the page sent them: nothing checks them against the card or bank APIs. The `cardsubscription` webhooks are the source of truth for the cards, and the bank linking webhooks for the bank. When the link has a `customerReferenceId`, a card enrolled by its number carries that reference. A card that came in through a bank connection does not. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**subscription_ids** | **List[str]** | Card subscriptions the page reports it created. | [optional] 
**card_ids** | **List[str]** | Cards the page reports it enrolled. | [optional] 
**bank_link_ids** | **List[str]** | Bank links the page reports it completed. | [optional] 
**summary** | **Dict[str, int]** | Up to 10 counts the page reports. Each name is 1 to 40 letters and digits and starts with a letter.  | [optional] 

## Example

```python
from astrada.models.enrollment_link_session_outcome import EnrollmentLinkSessionOutcome

body = {'bankLinkIds': ['x'],
        'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
        'subscriptionIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
        'summary': {}}
# Read a EnrollmentLinkSessionOutcome from a JSON body as the API sends it (the dict json.loads gives).
enrollment_link_session_outcome = EnrollmentLinkSessionOutcome.from_dict(body)
assert enrollment_link_session_outcome is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(enrollment_link_session_outcome.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


