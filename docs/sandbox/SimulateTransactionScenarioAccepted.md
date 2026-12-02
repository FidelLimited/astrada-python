# SimulateTransactionScenarioAccepted


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**transactions** | [**List[SimulateTransactionScenarioTransaction]**](SimulateTransactionScenarioTransaction.md) | The transactions created by the scenario. Each entry lists the ids of the transaction messages published for that transaction; use &#x60;GET /transaction-messages/{transactionMessageId}&#x60; to retrieve each message once it has been processed.  | 
**network** | **str** (`astrada.NetworkCode`) | The card network the scenario ran on. Always returned by the sandbox API; optional here so a client keeps working against a server that does not send it.  | [optional] 
**network_source** | **str** (`astrada.SimulationNetworkSource`) | Where &#x60;network&#x60; came from. Always returned together with &#x60;network&#x60;. - &#x60;request&#x60;: the &#x60;network&#x60; field of the request. - &#x60;card&#x60;: the card&#39;s own network. - &#x60;scenarioDefault&#x60;: the scenario&#39;s own default network, because the   request had no &#x60;network&#x60; and the card&#39;s network could not be read:   the access token lacks &#x60;cards:read&#x60;, the card is not found, the   read fails, or the card&#39;s network is not one of the &#x60;network&#x60;   values. The message times then follow the scenario&#39;s network,   which may not be the card&#39;s.  | [optional] 

## Example

```python
from astrada.sandbox.models.simulate_transaction_scenario_accepted import SimulateTransactionScenarioAccepted

body = {'network': 'VISA',
        'networkSource': 'request',
        'transactions': [{'messageIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b']}]}
# Read a SimulateTransactionScenarioAccepted from a JSON body as the API sends it (the dict json.loads gives).
simulate_transaction_scenario_accepted = SimulateTransactionScenarioAccepted.from_dict(body)
assert simulate_transaction_scenario_accepted is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(simulate_transaction_scenario_accepted.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


