# BankInstitutionIncident

An outage or maintenance the bank data provider published for the bank.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**title** | **str** | The provider&#39;s title for the incident. | [optional] 
**started_at** | **str** | When the incident started, as the provider published it. | [optional] 
**ended_at** | **str** | When the incident ended, as the provider published it. Null while it is open. | [optional] 
**status** | **str** | The status on the provider&#39;s latest update to the incident. | [optional] 
**update** | **str** | The text of the provider&#39;s latest update to the incident. | [optional] 

## Example

```python
from astrada.banking.models.bank_institution_incident import BankInstitutionIncident

body = {'endedAt': 'standin',
        'startedAt': 'standin',
        'status': 'standin',
        'title': 'standin',
        'update': 'standin'}
# Read a BankInstitutionIncident from a JSON body as the API sends it (the dict json.loads gives).
bank_institution_incident = BankInstitutionIncident.from_dict(body)
assert bank_institution_incident is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_institution_incident.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


