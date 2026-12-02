# BankAccountUpdateParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**card_ids** | **List[str]** | The identifiers of cards to link to this bank account for transaction matching. Send an empty array to unlink all cards. Every card must be enrolled in the bank account&#39;s subaccount; a card being added from another subaccount answers &#x60;422&#x60; and nothing is saved. Cards already linked are not checked again. At most 100 ids. | 
**backfill** | [**BankAccountCardsUpdateBackfill**](BankAccountCardsUpdateBackfill.md) |  | [optional] 
**state** | **str** (`astrada.BankAccountState`) | Set to &#x60;disconnected&#x60; to stop this account&#39;s feed and remove its card links while keeping the account, its transactions and its matches readable. With &#x60;cardId&#x60;, see that field: the account can keep feeding its other cards. This endpoint cannot set it back: a new bank link to the same bank creates a new bank account, and this one stays &#x60;disconnected&#x60;. When this is the connection&#39;s last active account, the connection at the bank is ended too. Disconnecting an account that is already disconnected, or one that was deleted, answers &#x60;200&#x60; and sends no webhook (an id that never existed still answers &#x60;404&#x60;). Use &#x60;DELETE /bank-accounts/{bankAccountId}&#x60; to remove the account and its transactions. | 
**reason** | **str** | Optional free-text reason recorded with the disconnect. Sent as &#x60;reason&#x60; on &#x60;bankaccount.state_changed&#x60;. Default &#x60;subscription_deactivated&#x60;. | [optional] 
**card_id** | **str** | Optional SCOPE for the disconnect. Omit for the historical account-scoped behaviour: the whole account is torn down and every card on it loses the feed. Supply the card that was deactivated to scope it to that card: its link is removed and the account keeps feeding any other cards attached to it. Disconnecting the last remaining card still tears the account down, so a single-card account behaves identically either way.  | [optional] 

## Example

```python
from astrada.banking.models.bank_account_update_params import BankAccountUpdateParams

body = {'backfill': {'endDate': '2026-01-15', 'startDate': '2026-01-15'},
        'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b']}
# Read a BankAccountUpdateParams from a JSON body as the API sends it (the dict json.loads gives).
bank_account_update_params = BankAccountUpdateParams.from_dict(body)
assert bank_account_update_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_update_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


