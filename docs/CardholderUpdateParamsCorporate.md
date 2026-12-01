# CardholderUpdateParamsCorporate

The corporate entity that this cardholder is associated with. `legalEntity` is set by the card network and cannot be changed here: it is ignored if sent, and the stored value is kept.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The company ID to store on the cardholder, the same value a network bulk feed supplies. See &#x60;cardholder.corporate.id&#x60;. | [optional] 
**employee_id** | **str** | The unique identifier of the employee | [optional] 
**alternative_employee_id** | **str** | An alternative employee identifier, typically configured for specific enterprise integrations. | [optional] 

## Example

```python
from astrada.models.cardholder_update_params_corporate import CardholderUpdateParamsCorporate

body = {'alternativeEmployeeId': 'standin', 'employeeId': 'standin', 'id': 'standin'}
# Read a CardholderUpdateParamsCorporate from a JSON body as the API sends it (the dict json.loads gives).
cardholder_update_params_corporate = CardholderUpdateParamsCorporate.from_dict(body)
assert cardholder_update_params_corporate is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(cardholder_update_params_corporate.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


