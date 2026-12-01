# SimulateTransactionScenarioAccepted


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**transactions** | [**List[SimulateTransactionScenarioTransaction]**](SimulateTransactionScenarioTransaction.md) | The transactions created by the scenario. Each entry lists the ids of the transaction messages published for that transaction; use &#x60;GET /transaction-messages/{transactionMessageId}&#x60; to retrieve each message once it has been processed.  | 

## Example

```python
from astrada.sandbox.models.simulate_transaction_scenario_accepted import SimulateTransactionScenarioAccepted

body = {'transactions': [{'messageIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b']}]}
# Read a SimulateTransactionScenarioAccepted from a JSON body as the API sends it (the dict json.loads gives).
simulate_transaction_scenario_accepted = SimulateTransactionScenarioAccepted.from_dict(body)
assert simulate_transaction_scenario_accepted is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(simulate_transaction_scenario_accepted.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


