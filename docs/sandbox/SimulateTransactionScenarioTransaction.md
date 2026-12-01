# SimulateTransactionScenarioTransaction

One transaction the scenario created, with the ids of its published messages.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**message_ids** | **List[str]** |  | 

## Example

```python
from astrada.sandbox.models.simulate_transaction_scenario_transaction import SimulateTransactionScenarioTransaction

body = {'messageIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b']}
# Read a SimulateTransactionScenarioTransaction from a JSON body as the API sends it (the dict json.loads gives).
simulate_transaction_scenario_transaction = SimulateTransactionScenarioTransaction.from_dict(body)
assert simulate_transaction_scenario_transaction is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(simulate_transaction_scenario_transaction.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


