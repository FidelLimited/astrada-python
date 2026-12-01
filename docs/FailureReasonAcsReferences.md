# FailureReasonAcsReferences

3DS ACS reference identifiers, when returned by the issuer; useful when escalating to the issuer.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**acs_transaction_id** | **str** |  | [optional] 
**acs_reference_number** | **str** |  | [optional] 
**ds_transaction_id** | **str** |  | [optional] 

## Example

```python
from astrada.models.failure_reason_acs_references import FailureReasonAcsReferences

body = {'acsReferenceNumber': 'standin', 'acsTransactionId': 'standin', 'dsTransactionId': 'standin'}
# Read a FailureReasonAcsReferences from a JSON body as the API sends it (the dict json.loads gives).
failure_reason_acs_references = FailureReasonAcsReferences.from_dict(body)
assert failure_reason_acs_references is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(failure_reason_acs_references.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


