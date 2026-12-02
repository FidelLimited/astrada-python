# SimulateTransactionRequest

Starts a new simulated transaction on an enrolled sandbox card by publishing a single transaction message. Every field other than `cardId` and `type` is optional and falls back to a default. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_id** | **str** | The identifier of the enrolled card to transact against. The card must belong to the account of the access token; the subaccount and, unless &#x60;network&#x60; is given, the network are read from the card.  | 
**type** | **str** (`astrada.SimulationTransactionType`) | The first message of the new transaction. - &#x60;authorization&#x60;: publishes an authorization request, creating a   &#x60;PENDING&#x60; transaction with &#x60;amount&#x60; on hold. - &#x60;settlement&#x60;: publishes a clearing with no prior authorization,   creating a &#x60;SETTLED&#x60; transaction with &#x60;amount&#x60; settled and nothing on   hold. A later &#x60;authorization&#x60; step on the transaction joins it.  | 
**amount** | **int** | Transaction amount in minor units of &#x60;currency&#x60;, by its ISO 4217 exponent (for example &#x60;4500&#x60; for 45.00 USD, &#x60;450&#x60; for 450 JPY). Defaults to &#x60;4500&#x60;. Amounts you read back are decimals in the main unit (&#x60;4500&#x60; USD reads back as &#x60;45.00&#x60;).  | [optional] 
**currency** | **str** | ISO 4217 three-letter currency code of the transaction, case insensitive. Must be a currency transactions can be made in; fund codes and precious metals are rejected with &#x60;400&#x60;. Defaults to &#x60;USD&#x60;.  | [optional] 
**network** | **str** (`astrada.NetworkCode`) | Card network the message is published on. Defaults to the card&#39;s own network; the request is rejected with &#x60;400&#x60; when this field is omitted and the card has no network or one outside this list.  | [optional] 
**merchant** | [**SimulateTransactionRequestMerchant**](SimulateTransactionRequestMerchant.md) |  | [optional] 
**date_time** | **datetime** | Timestamp of the message, ISO 8601 with a timezone offset. Must not be in the future. Defaults to the time of the request.  | [optional] 

## Example

```python
from astrada.sandbox.models.simulate_transaction_request import SimulateTransactionRequest

body = {'amount': 1,
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'currency': 'xxx',
        'dateTime': '2026-01-15T10:00:00Z',
        'merchant': {'city': 'standin', 'country': 'x', 'mcc': 'x', 'name': 'x'},
        'network': 'VISA',
        'type': 'authorization'}
# Read a SimulateTransactionRequest from a JSON body as the API sends it (the dict json.loads gives).
simulate_transaction_request = SimulateTransactionRequest.from_dict(body)
assert simulate_transaction_request is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(simulate_transaction_request.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


