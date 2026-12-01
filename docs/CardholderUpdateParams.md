# CardholderUpdateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**subaccount_id** | **str** | The unique identifier of the subaccount related to the card | 
**first_name** | **str** | The first name of the cardholder | [optional] 
**last_name** | **str** | The last name of the cardholder | [optional] 
**email** | **str** | Cardholder email address | [optional] 
**postal_code** | **str** | Cardholder postal code. Format varies by country; no validation or normalization is applied. | [optional] 
**corporate** | [**CardholderUpdateParamsCorporate**](CardholderUpdateParamsCorporate.md) |  | [optional] 

## Example

```python
from astrada.models.cardholder_update_params import CardholderUpdateParams

body = {'corporate': {'alternativeEmployeeId': 'standin', 'employeeId': 'standin', 'id': 'standin'},
        'email': 'someone@example.com',
        'firstName': 'standin',
        'lastName': 'standin',
        'postalCode': 'standin',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a CardholderUpdateParams from a JSON body as the API sends it (the dict json.loads gives).
cardholder_update_params = CardholderUpdateParams.from_dict(body)
assert cardholder_update_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(cardholder_update_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


