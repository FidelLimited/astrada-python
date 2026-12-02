# SubaccountUpdateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**configurations** | [**CreateSubaccountConfigurations**](CreateSubaccountConfigurations.md) |  | [optional] 
**name** | **str** |  | [optional] 
**verification_policy** | [**VerificationPolicy**](VerificationPolicy.md) | Set or clear fields of the subaccount&#39;s card verification policy. Fields you send replace those fields and fields you leave out keep their value; the policy as a whole cannot be sent as &#x60;null&#x60;. Customers may set any level above LOW (MEDIUM, HIGH, HIGHEST), send a null level to clear the override, toggle the &#x60;sandbox&#x60; test flag, and set &#x60;failedAttemptLockout&#x60;. LOW is internal-only and is rejected on this endpoint.  | [optional] 
**enrollment_policy** | [**CustomerEnrollmentPolicy**](CustomerEnrollmentPolicy.md) |  | [optional] 
**merchant_enrichment_enabled** | **bool** | Turn merchant enrichment on or off for this subaccount. Turning it on works only when Astrada has turned it on for your account (on request); otherwise the request is refused. Turning it off always works. Leave it out to keep the current value.  | [optional] 

## Example

```python
from astrada.models.subaccount_update_params import SubaccountUpdateParams

body = {'configurations': {'AMEX': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                        'blockedFundingCardTypes': ['DEBIT']},
                                    'countries': ['USA'],
                                    'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                          'blockedFundingCardTypes': ['DEBIT']}},
                           'MASTERCARD': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                              'blockedFundingCardTypes': ['DEBIT']},
                                          'countries': ['USA'],
                                          'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                'blockedFundingCardTypes': ['DEBIT']}},
                           'VISA': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                        'blockedFundingCardTypes': ['DEBIT']},
                                    'countries': ['USA'],
                                    'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                          'blockedFundingCardTypes': ['DEBIT']}}},
        'enrollmentPolicy': {'bankEnrollment': 'off', 'bulkEnrollment': 'off', 'cardEnrollment': True},
        'merchantEnrichmentEnabled': True,
        'name': 'standin',
        'verificationPolicy': {'failedAttemptLockout': True,
                               'sandbox': True,
                               'stripeValidationLevel': 'HIGHEST'}}
# Read a SubaccountUpdateParams from a JSON body as the API sends it (the dict json.loads gives).
subaccount_update_params = SubaccountUpdateParams.from_dict(body)
assert subaccount_update_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_update_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


