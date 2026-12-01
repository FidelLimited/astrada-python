# TransactionMessageAcceptor

The details relating to the acceptor (merchant) that initiated the transaction message.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**acquirer_id** | **str** | The identifier of the acquirer/processor used by the acceptor as assigned by the network. | 
**city** | **str** | The acceptor&#39;s registered city. Defined by the acquirer/processor. | 
**country** | **str** | The acceptor&#39;s registered country following ISO 3166 alpha-3. | [optional] 
**id** | **str** | The identifier of the payment acceptor (merchant) as assigned by the acquirer/processor. | 
**mcc** | **str** | The Merchant Category Code provided by the acquirer/processor. Used to classify businesses by the types of goods provided or services rendered. | 
**name** | **str** | The acceptor (merchant) name. | 
**state** | **str** | The acceptor&#39;s registered state (e.g. Michigan) as assigned by the acquirer/processor. | 

## Example

```python
from astrada.models.transaction_message_acceptor import TransactionMessageAcceptor

body = {'acquirerId': 'standin',
        'city': 'standin',
        'country': 'standin',
        'id': 'standin',
        'mcc': 'standin',
        'name': 'standin',
        'state': 'standin'}
# Read a TransactionMessageAcceptor from a JSON body as the API sends it (the dict json.loads gives).
transaction_message_acceptor = TransactionMessageAcceptor.from_dict(body)
assert transaction_message_acceptor is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_message_acceptor.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


