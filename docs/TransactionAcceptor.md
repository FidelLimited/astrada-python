# TransactionAcceptor

The details relating to the acceptor (merchant) from the latest transaction message.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**city** | **str** | The acceptor&#39;s registered city. Defined by the acquirer/processor. | 
**country** | **str** | The acceptor&#39;s registered country following ISO 3166 alpha-3. | 
**mcc** | **str** | The Merchant Category Code provided by the acquirer/processor. Used to classify businesses by the types of goods provided or services rendered. | 
**state** | **str** | The acceptor&#39;s registered state (e.g. Michigan) as assigned by the acquirer/processor. | 

## Example

```python
from astrada.models.transaction_acceptor import TransactionAcceptor

body = {'city': 'standin', 'country': 'standin', 'mcc': 'standin', 'state': 'standin'}
# Read a TransactionAcceptor from a JSON body as the API sends it (the dict json.loads gives).
transaction_acceptor = TransactionAcceptor.from_dict(body)
assert transaction_acceptor is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_acceptor.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


