# BankAccountCardsUpdateBackfill

Optional backfill configuration to import historical bank transactions for the linked card.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**start_date** | **date** | Start date for the backfill range in YYYY-MM-DD format. | [optional] 
**end_date** | **date** | End date for the backfill range in YYYY-MM-DD format. | [optional] 

## Example

```python
from astrada.banking.models.bank_account_cards_update_backfill import BankAccountCardsUpdateBackfill

body = {'endDate': '2026-01-15', 'startDate': '2026-01-15'}
# Read a BankAccountCardsUpdateBackfill from a JSON body as the API sends it (the dict json.loads gives).
bank_account_cards_update_backfill = BankAccountCardsUpdateBackfill.from_dict(body)
assert bank_account_cards_update_backfill is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_cards_update_backfill.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


