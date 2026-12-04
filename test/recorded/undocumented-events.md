Webhook bodies the API sends but the Event Types reference does not describe (Peter, 2026-12-01: keep
transaction.match.deleted, do not document it). Same format as event-types.md next to it; test_v3_layer
reads both. The body carries matchId, bankTransactionId, cardTransactionId and a non-null reason
(bank_transaction_retired or rematch_superseded).

## transaction.match.deleted

```json
{
  "matchId": "b1c2d3e4-f5a6-7b8c-9d0e-1f2a3b4c5d6e",
  "bankTransactionId": "7f2a9c4e-3b1d-4e8f-a5c7-6d0e2f9b8a3c",
  "cardTransactionId": "9c8b7a6d-5e4f-3c2b-1a0d-9e8f7c6b5a4d",
  "reason": "rematch_superseded"
}
```
