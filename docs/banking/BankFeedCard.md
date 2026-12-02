# BankFeedCard

A card created from a bank account at bank-link completion (a `bank-feed` enrollment), with its subscription.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The minted card&#39;s identifier on the cards platform. | 
**subscription_id** | **str** | The bank-feed card subscription created by the mint. | 
**last4digits** | **str** | The card number&#39;s last 4; equals this account&#39;s mask by construction. | 
**network** | **str** | The card network when the institution implies it (e.g. &#x60;amex&#x60;); null until a PAN enrollment upgrades the card in place. | 
**enrollment_type** | **str** (`astrada.EnrollmentType`) | Always &#x60;bank-feed&#x60;; the enrollment transport this card was materialized through. | 

## Example

```python
from astrada.banking.models.bank_feed_card import BankFeedCard

body = {'enrollmentType': 'bank-feed',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'last4digits': 'x',
        'network': 'standin',
        'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankFeedCard from a JSON body as the API sends it (the dict json.loads gives).
bank_feed_card = BankFeedCard.from_dict(body)
assert bank_feed_card is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_feed_card.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


