# Card


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**CardLinks**](CardLinks.md) |  | 
**embedded** | [**CardEmbedded**](CardEmbedded.md) |  | [optional] 
**id** | **str** | The unique identifier of this card entity. | 
**account_id** | **str** | The unique identifier of the account related to this entity. | [optional] 
**subaccount_id** | **str** | The unique identifier of the subaccount related to this entity. | 
**expiry_month** | **int** | The month the card expires, 1 to 12. A card from a bank sign-in shows 12/2099 until the card is entered by number. When the issuer sends no expiry, Astrada sets a date 24 months after it first received the card. | 
**expiry_year** | **int** | The year the card expires, in YYYY format. See &#x60;expiryMonth&#x60; for the values that stand in for a missing expiry. | 
**first6digits** | **str** | The first 6 digits of the card number (PAN). Nullable for bank-derived cards (created from a bank connection, where the full PAN is never seen); populated when known (e.g. the SDK captured the BIN before pivoting to the bank flow) and attached when the card is later PAN-enrolled (upgrade-in-place keeps the same card id).  | [optional] 
**last4digits** | **str** | The last 4 digits of the card number (PAN). | 
**network** | **str** (`astrada.Network`) | The card network that processes payments for this card. &#x60;null&#x60; occurs only on bank-derived cards whose institution cannot reveal the network from bank data, until the card is PAN-enrolled (upgrade-in-place).  | [optional] 
**country** | **str** | The country of issuance for this card, as an ISO 3166-1 alpha-3 code. Any valid code can appear, so read this as an open string and accept codes your integration does not know.  | [deprecated list of values: The API takes any value here now; this enum keeps the values the SDK released, until the next major version.]
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when this resource was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.card import Card

body = {'_embedded': {'cardholder': {'_links': {'self': {'deprecation': 'standin',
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
        'updatedAt': '2026-01-15T10:00:00Z'}
# Read a Card from a JSON body as the API sends it (the dict json.loads gives).
card = Card.from_dict(body)
assert card is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(card.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


