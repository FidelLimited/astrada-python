# CardVerificationLinks


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_self** | [**Link**](Link.md) | The link to this verification resource. | 
**steps** | [**Link**](Link.md) | The link to this verification&#39;s steps (&#x60;/card-verifications/3ds/{verificationId}/steps&#x60;). | 
**current_step** | [**Link**](Link.md) | The link to the step the client should execute next. Absent once the verification reaches a terminal &#x60;state&#x60; (&#x60;completed&#x60; or &#x60;failed&#x60;).  | [optional] 

## Example

```python
from astrada.models.card_verification_links import CardVerificationLinks

body = {'currentStep': {'deprecation': 'standin',
                        'href': 'standin',
                        'hreflang': 'standin',
                        'name': 'standin',
                        'profile': 'standin',
                        'templated': True,
                        'title': 'standin',
                        'type': 'standin'},
        'self': {'deprecation': 'standin',
                 'href': 'standin',
                 'hreflang': 'standin',
                 'name': 'standin',
                 'profile': 'standin',
                 'templated': True,
                 'title': 'standin',
                 'type': 'standin'},
        'steps': {'deprecation': 'standin',
                  'href': 'standin',
                  'hreflang': 'standin',
                  'name': 'standin',
                  'profile': 'standin',
                  'templated': True,
                  'title': 'standin',
                  'type': 'standin'}}
# Read a CardVerificationLinks from a JSON body as the API sends it (the dict json.loads gives).
card_verification_links = CardVerificationLinks.from_dict(body)
assert card_verification_links is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_verification_links.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


