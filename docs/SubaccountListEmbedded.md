# SubaccountListEmbedded

The `_embedded` object of a list response, as the API sends it. The list methods (`list`, `list_all`) unwrap it: their `Page.items` holds what it lists. Kept so code that imports it keeps working.


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**subaccounts** | [**List[Subaccount]**](Subaccount.md) |  | 

## Example

```python
from astrada.models.subaccount_list_embedded import SubaccountListEmbedded

body = {'subaccounts': [{'_links': {'self': {'deprecation': 'standin',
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
                                                  'type': 'standin'}},
                         'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                         'amexProduct': {'clearing': {'enabled': True},
                                         'realTimeAuth': {'enabled': True}},
                         'bankLinkingPolicy': {'accountTypes': ['checking'],
                                               'defaultCountryCode': 'x',
                                               'defaultProvider': 'plaid',
                                               'pinnedInstitutionId': 'x',
                                               'plaidLinkCustomizationName': 'standin',
                                               'providers': ['plaid']},
                         'configurations': {'AMEX': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                         'blockedFundingCardTypes': ['DEBIT'],
                                                                         'countries': ['GBR']},
                                                     'countries': ['GBR'],
                                                     'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                           'blockedFundingCardTypes': ['DEBIT'],
                                                                           'countries': ['GBR']}},
                                            'MASTERCARD': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                               'blockedFundingCardTypes': ['DEBIT'],
                                                                               'countries': ['GBR']},
                                                           'countries': ['GBR'],
                                                           'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                                 'blockedFundingCardTypes': ['DEBIT'],
                                                                                 'countries': ['GBR']}},
                                            'VISA': {'bulk-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                         'blockedFundingCardTypes': ['DEBIT'],
                                                                         'countries': ['GBR']},
                                                     'countries': ['GBR'],
                                                     'single-enrollment': {'blockedCardTypes': ['CONSUMER'],
                                                                           'blockedFundingCardTypes': ['DEBIT'],
                                                                           'countries': ['GBR']}}},
                         'consentPolicy': {'allowedChannels': ['sdk-unified'], 'mode': 'off'},
                         'createdAt': '2026-01-15T10:00:00Z',
                         'enforceIssuerCountry': True,
                         'enrollmentPolicy': {'bankEnrollment': 'off',
                                              'bankEnrollmentLocked': True,
                                              'bulkEnrollment': 'off',
                                              'bulkEnrollmentEnabled': True,
                                              'cardEnrollment': True,
                                              'linkAnotherCard': True},
                         'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                         'merchantEnrichmentEnabled': False,
                         'name': 'standin',
                         'networkBlockedCards': {},
                         'plaidEndCustomer': {'enabled': True},
                         'updatedAt': '2026-01-15T10:00:00Z',
                         'verificationPolicy': {'failedAttemptLockout': True,
                                                'sandbox': True,
                                                'stripeValidationLevel': 'HIGHEST'}}]}
# Read a SubaccountListEmbedded from a JSON body as the API sends it (the dict json.loads gives).
subaccount_list_embedded = SubaccountListEmbedded.from_dict(body)
assert subaccount_list_embedded is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_list_embedded.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


