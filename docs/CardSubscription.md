# CardSubscription


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**CardSubscriptionLinks**](CardSubscriptionLinks.md) |  | 
**embedded** | [**CardSubscriptionEmbedded**](CardSubscriptionEmbedded.md) |  | [optional] 
**id** | **str** | The unique identifier of this subscription entity. | 
**account_id** | **str** | The unique identifier of the account related to this entity. | [optional] 
**subaccount_id** | **str** | The unique identifier of the subaccount related to this entity. | 
**card_id** | **str** | The unique identifier of the card related to this entity. | 
**customer_reference_id** | **str** | An optional id in UUID format passed by the customer to associate a context with the subscription. | [optional] 
**state** | **str** (`astrada.CardSubscriptionState`) | State of the subscription. &#x60;active&#x60; and &#x60;pending&#x60; subscriptions are both considered enrolled in Astrada&#39;s platform. A &#x60;pending&#x60; subscription is enrolled from a network roster while the card is still inactive at the network (e.g. Mastercard Smart Data &#x60;I&#x60; status): it is customer-visible but has not yet received a transaction. It exits only by promotion to &#x60;active&#x60; (a later roster &#x60;active&#x60; record or the card&#39;s first clearing transaction), explicit deactivation, or expiry. Virtual cards are excluded from &#x60;pending&#x60; enrollment.  &#x60;creating&#x60; and &#x60;deactivating&#x60; are short-lived. &#x60;creating&#x60; appears while a &#x60;cardholder-single&#x60; subscription is being set up with the network; it then becomes &#x60;reqSCA&#x60; or &#x60;failed-to-create&#x60;. &#x60;deactivating&#x60; appears while a &#x60;network-bulk&#x60; subscription is being ended with the network; it then becomes &#x60;deactivated&#x60;. When you read either one, read the subscription again later. Neither can be used as a &#x60;state&#x60; filter.  | 
**deactivation_reason** | [**CardSubscriptionDeactivationReason**](CardSubscriptionDeactivationReason.md) (`astrada.CardSubscriptionDeactivationReason`) | The reason given when this subscription was deactivated. Only present on a deactivated subscription that was given a reason; the field is left out otherwise. New values may be added, so treat an unknown value as &#x60;other&#x60;.  | [optional] 
**effective_date** | **datetime** | Date and time when this card subscription will be activated and start receiving data, in UTC, following ISO 8601 format. | 
**expiration_date** | **datetime** | The card&#39;s expiry (the end of its expiry month), in UTC, following ISO 8601 format. A &#x60;pending&#x60; subscription moves to &#x60;expired&#x60; when it passes; an &#x60;active&#x60; one keeps receiving data. On a deactivated subscription it is the time of deactivation. | 
**network_bulk_feed_id** | **str** | The unique identifier of the network bulk feed associated with this card subscription. Present when the &#x60;enrollmentType&#x60; is &#x60;network-bulk&#x60;, null otherwise. | [optional] 
**bank_account_id** | **str** | The bank account this subscription&#39;s card was originally materialized from; present only when &#x60;enrollmentType&#x60; is &#x60;bank-feed&#x60; (the analog of &#x60;networkBulkFeedId&#x60; for bank-connected enrollments). This is provenance and does not re-point if a re-link later attaches the card to a successor account; the current link surface is the bank account&#39;s &#x60;cardIds&#x60;. | [optional] 
**enrollment_type** | **str** (`astrada.EnrollmentType`) | The flow that led to the creation of the card subscription. &#x60;cardholder-single&#x60; refers to enrollments where cardholders themselves are responsible for inputting card data and where a single card is attempted at a time. &#x60;network-bulk&#x60; refers to enrollments where card data will be captured by Astrada using network data sources (eg Mastercard Smart Data) and where many cards may be attempted at once. &#x60;bank-feed&#x60; refers to cards materialized from a bank connection (e.g. American Express via the hosted bank-linking flow); the bank-side analog of &#x60;network-bulk&#x60;, with &#x60;bankAccountId&#x60; as the back-reference. A &#x60;cardholder-single&#x60; Visa or Mastercard subscription becomes &#x60;network-bulk&#x60;, keeping its id, when the same card later arrives in a network bulk feed on its subaccount; it can then no longer be deactivated with &#x60;PATCH&#x60;. | 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when this resource was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.card_subscription import CardSubscription

body = {'_embedded': {'card': {'_embedded': {'cardholder': {'_links': {'self': {'deprecation': 'standin',
                                                                                'href': 'standin',
                                                                                'hreflang': 'standin',
                                                                                'name': 'standin',
                                                                                'profile': 'standin',
                                                                                'templated': True,
                                                                                'title': 'standin',
                                                                                'type': 'standin'}},
                                                            'corporate': {'alternativeEmployeeId': 'standin',
                                                                          'employeeId': 'standin',
                                                                          'id': 'standin',
                                                                          'legalEntity': {'id': 'x',
                                                                                          'name': 'x'},
                                                                          'networkToken': 'x'},
                                                            'createdAt': '2026-01-15T10:00:00Z',
                                                            'email': 'someone@example.com',
                                                            'firstName': 'standin',
                                                            'lastName': 'standin',
                                                            'postalCode': 'standin',
                                                            'updatedAt': '2026-01-15T10:00:00Z'}},
                               '_links': {'cardholder': {'deprecation': 'standin',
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
                               'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'country': 'USA',
                               'createdAt': '2026-01-15T10:00:00Z',
                               'expiryMonth': 1,
                               'expiryYear': 1,
                               'first6digits': 'standin',
                               'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'last4digits': 'standin',
                               'network': 'visa',
                               'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                               'updatedAt': '2026-01-15T10:00:00Z'},
                      'cardholder': {'_links': {'self': {'deprecation': 'standin',
                                                         'href': 'standin',
                                                         'hreflang': 'standin',
                                                         'name': 'standin',
                                                         'profile': 'standin',
                                                         'templated': True,
                                                         'title': 'standin',
                                                         'type': 'standin'}},
                                     'corporate': {'alternativeEmployeeId': 'standin',
                                                   'employeeId': 'standin',
                                                   'id': 'standin',
                                                   'legalEntity': {'id': 'x', 'name': 'x'},
                                                   'networkToken': 'x'},
                                     'createdAt': '2026-01-15T10:00:00Z',
                                     'email': 'someone@example.com',
                                     'firstName': 'standin',
                                     'lastName': 'standin',
                                     'postalCode': 'standin',
                                     'updatedAt': '2026-01-15T10:00:00Z'}},
        '_links': {'bankAccount': {'deprecation': 'standin',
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
                            'type': 'standin'},
                   'verifications': {'deprecation': 'standin',
                                     'href': 'standin',
                                     'hreflang': 'standin',
                                     'name': 'standin',
                                     'profile': 'standin',
                                     'templated': True,
                                     'title': 'standin',
                                     'type': 'standin'}},
        'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'bankAccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'createdAt': '2026-01-15T10:00:00Z',
        'customerReferenceId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'deactivationReason': 'card_lost',
        'effectiveDate': '2026-01-15T10:00:00Z',
        'enrollmentType': 'cardholder-single',
        'expirationDate': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'networkBulkFeedId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'state': 'creating',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a CardSubscription from a JSON body as the API sends it (the dict json.loads gives).
card_subscription = CardSubscription.from_dict(body)
assert card_subscription is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card_subscription.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


