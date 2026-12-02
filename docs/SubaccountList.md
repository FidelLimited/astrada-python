# SubaccountList


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**embedded** | [**SubaccountListEmbedded**](SubaccountListEmbedded.md) |  | 
**links** | [**PageLinks**](PageLinks.md) |  | 

## Example

```python
from astrada.models.subaccount_list import SubaccountList

body = {'_embedded': {'subaccounts': [{'_links': {'self': {'deprecation': 'standin',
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
                                       'consentPolicy': {'allowedChannels': ['sdk-unified'],
                                                         'mode': 'off'},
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
                                                              'stripeValidationLevel': 'HIGHEST'}}]},
        '_links': {'next': {'deprecation': 'standin',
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
                            'type': 'standin'}}}
# Read a SubaccountList from a JSON body as the API sends it (the dict json.loads gives).
subaccount_list = SubaccountList.from_dict(body)
assert subaccount_list is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(subaccount_list.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


