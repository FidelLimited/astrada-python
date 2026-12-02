# BankTransactionWebhooksParams


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**ids** | **List[str]** | List of bank transaction identifiers to emit webhooks for. Must contain at least one ID. | 
**webhooks** | **List[str]** (items: `astrada.EventType`) | The types of webhook events to emit. Leave it out and only &#x60;banktransaction.created&#x60; is sent. | [optional] 
**force_rematch** | **bool** | Set to &#x60;true&#x60; to re-run the matching algorithm for the named transactions before emitting webhooks. Transactions that already have a match are genuinely re-scored: the existing match id is preserved when the pairing survives, updated when a better pairing exists, and removed when the movement no longer matches. | [optional] [default to False]
**dispatch_unmatched** | **bool** | After the re-match, emit the standalone bank-only feed entry for each named transaction the matcher left unmatched (idempotent per transaction; already-emitted standalones are skipped). Requires &#x60;forceRematch: true&#x60; and &#x60;webhooks&#x60; to include &#x60;transaction.match.created&#x60;; the request is rejected with &#x60;400&#x60; otherwise, because only a same-run re-match can distinguish a genuinely unmatched movement from a duplicate of an already-settled purchase. | [optional] [default to False]

## Example

```python
from astrada.banking.models.bank_transaction_webhooks_params import BankTransactionWebhooksParams

body = {'dispatchUnmatched': True,
        'forceRematch': True,
        'ids': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
        'webhooks': ['banktransaction.created']}
# Read a BankTransactionWebhooksParams from a JSON body as the API sends it (the dict json.loads gives).
bank_transaction_webhooks_params = BankTransactionWebhooksParams.from_dict(body)
assert bank_transaction_webhooks_params is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_transaction_webhooks_params.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


