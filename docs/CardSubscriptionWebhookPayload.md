# CardSubscriptionWebhookPayload

Body of `cardsubscription.created` and `cardsubscription.updated`: the card subscription as the event recorded it. Unlike `GET /card-subscriptions/{subscriptionId}`, it never carries `deactivationReason` or `_embedded`, and `_links` has no `verifications`. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**CardSubscriptionWebhookPayloadLinks**](CardSubscriptionWebhookPayloadLinks.md) |  | 
**id** | **str** | The unique identifier of this subscription entity. | 
**subaccount_id** | **str** | The unique identifier of the subaccount related to this entity. | 
**card_id** | **str** | The unique identifier of the card related to this entity. | 
**customer_reference_id** | **str** | The id the customer passed to associate a context with the subscription, or &#x60;null&#x60;. | 
**state** | **str** | State of the subscription, one of the &#x60;state&#x60; values of the Card Subscription resource. Passed through from the event, so treat an unknown value as not enrolled.  | 
**effective_date** | **datetime** | Date and time when this card subscription will be activated and start receiving data, in UTC, following ISO 8601 format. | 
**expiration_date** | **datetime** | The card&#39;s expiry (the end of its expiry month), in UTC, following ISO 8601 format. A &#x60;pending&#x60; subscription moves to &#x60;expired&#x60; when it passes; an &#x60;active&#x60; one keeps receiving data. On a deactivated subscription it is the time of deactivation. | 
**network_bulk_feed_id** | **str** | The network bulk feed of a &#x60;network-bulk&#x60; subscription, &#x60;null&#x60; otherwise. | 
**bank_account_id** | **str** | The bank account the card was linked to or created from, &#x60;null&#x60; when there is none. | 
**enrollment_type** | **str** (`astrada.EnrollmentType`) | The flow that led to the creation of the card subscription. &#x60;cardholder-single&#x60; refers to enrollments where cardholders themselves are responsible for inputting card data and where a single card is attempted at a time. &#x60;network-bulk&#x60; refers to enrollments where card data will be captured by Astrada using network data sources (eg Mastercard Smart Data) and where many cards may be attempted at once. &#x60;bank-feed&#x60; refers to cards materialized from a bank connection (e.g. American Express via the hosted bank-linking flow); the bank-side analog of &#x60;network-bulk&#x60;, with &#x60;bankAccountId&#x60; as the back-reference. A &#x60;cardholder-single&#x60; Visa or Mastercard subscription becomes &#x60;network-bulk&#x60;, keeping its id, when the same card later arrives in a network bulk feed on its subaccount; it can then no longer be deactivated with &#x60;PATCH&#x60;. | 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when this resource was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.card_subscription_webhook_payload import CardSubscriptionWebhookPayload

body = {'_links': {'bankAccount': {'deprecation': 'standin',
                                   'href': 'standin',
                                   'hreflang': 'standin',
                                   'name': 'standin',
                                   'profile': 'standin',
                                   'templated': True,
                                   'title': 'standin',
                                   'type': 'standin'},
                   'card': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'},
                   'networkBulkFeed': {'deprecation': 'standin',
                                       'href': 'standin',
                                       'hreflang': 'standin',
                                       'name': 'standin',
                                       'profile': 'standin',
                                       'templated': True,
                                       'title': 'standin',
                                       'type': 'standin'},
                   'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'createdAt': '2026-01-15T10:00:00Z',
        'customerReferenceId': 'standin',
        'effectiveDate': '2026-01-15T10:00:00Z',
        'enrollmentType': 'cardholder-single',
        'expirationDate': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'networkBulkFeedId': 'standin',
        'state': 'standin',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a CardSubscriptionWebhookPayload from a JSON body as the API sends it (the dict json.loads gives).
card_subscription_webhook_payload = CardSubscriptionWebhookPayload.from_dict(body)
assert card_subscription_webhook_payload is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_subscription_webhook_payload.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


