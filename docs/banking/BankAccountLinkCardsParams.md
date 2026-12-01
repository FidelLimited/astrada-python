# BankAccountLinkCardsParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**subaccount_id** | **str** | The subaccount whose enrolled cards and bank accounts to match. | 

## Example

```python
from astrada.banking.models.bank_account_link_cards_params import BankAccountLinkCardsParams

body = {'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankAccountLinkCardsParams from a JSON body as the API sends it (the dict json.loads gives).
bank_account_link_cards_params = BankAccountLinkCardsParams.from_dict(body)
assert bank_account_link_cards_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_link_cards_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


