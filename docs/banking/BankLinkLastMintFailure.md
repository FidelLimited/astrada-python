# BankLinkLastMintFailure

Present once a completion attempt was aborted because card creation (the `bank-feed` mint) failed for one or more discovered credit accounts. The link stays pending and completion is retried; a later successful completion clears this field (an expired link keeps its last failure). `transient` failures resolve on retry; a `permanent` one keeps aborting until investigated. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**at** | **datetime** | When the failed completion attempt happened, in UTC, following ISO 8601 format. | [optional] 
**kind** | **str** (`astrada.BankLinkMintFailureKind`) | Whether the underlying failure is expected to clear on retry. | [optional] 
**failed_account_count** | **int** | How many discovered credit accounts failed to mint on the attempt. | [optional] 

## Example

```python
from astrada.banking.models.bank_link_last_mint_failure import BankLinkLastMintFailure

body = {'at': '2026-01-15T10:00:00Z', 'failedAccountCount': 1, 'kind': 'permanent'}
# Read a BankLinkLastMintFailure from a JSON body as the API sends it (the dict json.loads gives).
bank_link_last_mint_failure = BankLinkLastMintFailure.from_dict(body)
assert bank_link_last_mint_failure is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_last_mint_failure.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


