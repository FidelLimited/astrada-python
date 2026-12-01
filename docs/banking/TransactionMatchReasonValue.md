# TransactionMatchReasonValue

A number for `Amount` and `PreAuth` (the absolute amount), a string for `Date`, `Merchant` and `ReferenceId`; null when that side had no value.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------

## Example

```python
from astrada.banking.models.transaction_match_reason_value import TransactionMatchReasonValue

# A field of this type holds the value itself: one of float, str.
value: TransactionMatchReasonValue = 0.87
print(value)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


