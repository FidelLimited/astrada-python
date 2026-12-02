# BankSubscriptionInstitutionHealth

The bank data provider's health figures for this connection's bank. Null when the provider publishes none.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**success** | **float** | The share of the provider&#39;s recent transaction updates for this bank that succeeded, from 0 to 1. | [optional] 
**error_institution** | **float** | The share that failed because of the bank, from 0 to 1. | [optional] 
**error_provider** | **float** | The share that failed because of the provider, from 0 to 1. | [optional] 
**refresh_interval** | **str** (`astrada.InstitutionRefreshInterval`) | Whether the provider is refreshing this bank on schedule (&#x60;NORMAL&#x60;), late (&#x60;DELAYED&#x60;) or not at all (&#x60;STOPPED&#x60;). | [optional] 
**incidents** | [**List[BankInstitutionIncident]**](BankInstitutionIncident.md) | The provider&#39;s published outages and maintenance for this bank. | [optional] 
**observed_at** | **datetime** | When Astrada read these figures, in UTC, following ISO 8601 format. | [optional] 

## Example

```python
from astrada.banking.models.bank_subscription_institution_health import BankSubscriptionInstitutionHealth

body = {'errorInstitution': 1.0,
        'errorProvider': 1.0,
        'incidents': [{'endedAt': 'standin',
                       'startedAt': 'standin',
                       'status': 'standin',
                       'title': 'standin',
                       'update': 'standin'}],
        'observedAt': '2026-01-15T10:00:00Z',
        'refreshInterval': 'NORMAL',
        'success': 1.0}
# Read a BankSubscriptionInstitutionHealth from a JSON body as the API sends it (the dict json.loads gives).
bank_subscription_institution_health = BankSubscriptionInstitutionHealth.from_dict(body)
assert bank_subscription_institution_health is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_subscription_institution_health.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


