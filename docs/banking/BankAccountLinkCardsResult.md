# BankAccountLinkCardsResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**linked** | **Dict[str, List[str]]** | bankAccountId -&gt; cardIds linked in THIS run. | 

## Example

```python
from astrada.banking.models.bank_account_link_cards_result import BankAccountLinkCardsResult

body = {'linked': {}}
# Read a BankAccountLinkCardsResult from a JSON body as the API sends it (the dict json.loads gives).
bank_account_link_cards_result = BankAccountLinkCardsResult.from_dict(body)
assert bank_account_link_cards_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_link_cards_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


