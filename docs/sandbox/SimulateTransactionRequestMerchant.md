# SimulateTransactionRequestMerchant

The merchant (card acceptor) on the message. Defaults to a fixed sandbox coffee-shop merchant in the United States. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**name** | **str** | Merchant name, emitted as the transaction descriptor. | 
**mcc** | **str** | Four-digit merchant category code. | 
**city** | **str** | Merchant city. | [optional] 
**country** | **str** | Merchant country as an ISO 3166-1 alpha-3 code (for example &#x60;USA&#x60;, &#x60;GBR&#x60;, &#x60;FRA&#x60;), case insensitive; any other value is rejected with &#x60;400&#x60;. Defaults to &#x60;USA&#x60;.  | [optional] 

## Example

```python
from astrada.sandbox.models.simulate_transaction_request_merchant import SimulateTransactionRequestMerchant

body = {'city': 'standin', 'country': 'x', 'mcc': 'x', 'name': 'x'}
# Read a SimulateTransactionRequestMerchant from a JSON body as the API sends it (the dict json.loads gives).
simulate_transaction_request_merchant = SimulateTransactionRequestMerchant.from_dict(body)
assert simulate_transaction_request_merchant is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(simulate_transaction_request_merchant.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


