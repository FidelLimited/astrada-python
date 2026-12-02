# BankLinkFilters

The account filtering actually applied to this link, after resolution against the account's bank-linking policy. Echoes what the hosted session will offer; absent on links created before filtering existed. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**account_types** | **List[str]** (items: `astrada.BankLinkAccountType`) | Account types selectable in the hosted session. | [optional] 
**link_customization_name** | **str** | The Plaid Link customization this link asked for: the request&#39;s &#x60;filters.linkCustomizationName&#x60;, or else the bank-linking policy&#39;s &#x60;plaidLinkCustomizationName&#x60;. Absent when neither applies. When Plaid refused &#x60;amex_only&#x60; and the create was retried without it, this still reads &#x60;amex_only&#x60;, and the link&#39;s completion is still held to American Express institutions.  | [optional] 

## Example

```python
from astrada.banking.models.bank_link_filters import BankLinkFilters

body = {'accountTypes': ['checking'], 'linkCustomizationName': 'standin'}
# Read a BankLinkFilters from a JSON body as the API sends it (the dict json.loads gives).
bank_link_filters = BankLinkFilters.from_dict(body)
assert bank_link_filters is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_filters.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


