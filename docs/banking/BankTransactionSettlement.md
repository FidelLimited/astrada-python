# BankTransactionSettlement

Settlement outcome on the unified transaction feed. Present when the movement has settled live; null otherwise (unmatched, connector off, or shadow-only).

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**state** | **str** (`astrada.BankTransactionSettlementState`) |  | 
**emission_type** | **str** (`astrada.BankTransactionEmissionType`) |  | 
**emitted_at** | **datetime** | When the settlement was emitted to the feed. | 
**superseded_at** | **datetime** | When the settlement was superseded or corrected, if applicable. | 

## Example

```python
from astrada.banking.models.bank_transaction_settlement import BankTransactionSettlement

body = {'emissionType': 'early_clearing',
        'emittedAt': '2026-01-15T10:00:00Z',
        'state': 'settled',
        'supersededAt': '2026-01-15T10:00:00Z'}
# Read a BankTransactionSettlement from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_settlement = BankTransactionSettlement.from_dict(body)
assert bank_transaction_settlement is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_settlement.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


