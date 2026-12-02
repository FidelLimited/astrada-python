# BankAccountCardsUpdate


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_ids** | **List[str]** | The identifiers of cards to link to this bank account for transaction matching. Send an empty array to unlink all cards. Every card must be enrolled in the bank account&#39;s subaccount; a card being added from another subaccount answers &#x60;422&#x60; and nothing is saved. Cards already linked are not checked again. At most 100 ids. | 
**backfill** | [**BankAccountCardsUpdateBackfill**](BankAccountCardsUpdateBackfill.md) |  | [optional] 

## Example

```python
from astrada.banking.models.bank_account_cards_update import BankAccountCardsUpdate

body = {'backfill': {'endDate': '2026-01-15', 'startDate': '2026-01-15'},
        'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b']}
# Read a BankAccountCardsUpdate from a JSON body as the API sends it (the dict json.loads gives).
bank_account_cards_update = BankAccountCardsUpdate.from_dict(body)
assert bank_account_cards_update is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_cards_update.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


