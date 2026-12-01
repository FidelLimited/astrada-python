# SimulateTransactionAccepted


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**message_id** | **str** | The id of the transaction message that was published. Once it has been processed, use &#x60;GET /transaction-messages/{transactionMessageId}&#x60; to retrieve it, or &#x60;GET /transactions?transactionMessageId&#x3D;&#x60; to find the transaction it created or updated.  | 

## Example

```python
from astrada.sandbox.models.simulate_transaction_accepted import SimulateTransactionAccepted

body = {'messageId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a SimulateTransactionAccepted from a JSON body as the API sends it (the dict json.loads gives).
simulate_transaction_accepted = SimulateTransactionAccepted.from_dict(body)
assert simulate_transaction_accepted is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(simulate_transaction_accepted.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


