# NetworkBulkConfirmationCreateParamsBinInfo

Optional. The issuer details shown to the person who asked for the confirmation, in the `GET /bin-lookup` vocabulary. Stored as a display snapshot only; every field is optional. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**issuer_name** | **str** | The name of the issuing bank. | [optional] 
**issuer_country** | **str** | The country of the issuing bank, ISO 3166-1 alpha-3. | [optional] 
**type** | **str** | The card type, for example &#x60;COMMERCIAL&#x60;. | [optional] 
**funding_type** | **str** | The card funding type, for example &#x60;CREDIT&#x60;. | [optional] 

## Example

```python
from astrada.models.network_bulk_confirmation_create_params_bin_info import NetworkBulkConfirmationCreateParamsBinInfo

body = {'fundingType': 'standin',
        'issuerCountry': 'standin',
        'issuerName': 'standin',
        'type': 'standin'}
# Read a NetworkBulkConfirmationCreateParamsBinInfo from a JSON body as the API sends it (the dict json.loads gives).
network_bulk_confirmation_create_params_bin_info = NetworkBulkConfirmationCreateParamsBinInfo.from_dict(body)
assert network_bulk_confirmation_create_params_bin_info is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(network_bulk_confirmation_create_params_bin_info.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


