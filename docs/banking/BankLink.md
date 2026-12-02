# BankLink


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**BankLinkLinks**](BankLinkLinks.md) |  | 
**id** | **str** | The client-provided identifier of the bank link. Must be alphanumeric with hyphens and underscores only. | 
**account_id** | **str** | The unique identifier of the account that owns this bank link. | 
**subaccount_id** | **str** | The unique identifier of the subaccount associated with this bank link. | 
**state** | **str** (`astrada.BankLinkState`) | Current state of the bank link. - &#x60;pending&#x60;: The link has been created and is awaiting user enrollment. - &#x60;completed&#x60;: The user has successfully connected their bank account. - &#x60;expired&#x60;: The link has expired without being completed.  | 
**provider** | **str** (`astrada.BankLinkProvider`) | Open-banking provider this link was created on. Fixed at creation: every later operation on the link uses this value. Links created before provider selection existed are &#x60;plaid&#x60;.  | [optional] 
**hosted_link** | **str** | The hosted URL where the user can complete the bank enrollment. This link expires after 4 hours and is automatically refreshed when retrieved via GET. | 
**link_expires_at** | **datetime** | Date and time when the hosted link expires, in UTC, following ISO 8601 format. | 
**completed_at** | **datetime** | Date and time when the bank link enrollment was completed, in UTC, following ISO 8601 format. Only present when state is &#x60;completed&#x60;. | [optional] 
**last_rejection** | [**BankLinkLastRejection**](BankLinkLastRejection.md) |  | [optional] 
**last_mint_failure** | [**BankLinkLastMintFailure**](BankLinkLastMintFailure.md) |  | [optional] 
**filters** | [**BankLinkFilters**](BankLinkFilters.md) |  | [optional] 
**bank_accounts** | [**List[BankLinkBankAccount]**](BankLinkBankAccount.md) | Summary of bank accounts created from this link. Only present when state is &#x60;completed&#x60; and accounts exist. | [optional] 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.banking.models.bank_link import BankLink

body = {'_links': {'bankAccounts': [{'deprecation': 'standin',
                                     'href': 'standin',
                                     'hreflang': 'standin',
                                     'name': 'standin',
                                     'profile': 'standin',
                                     'templated': True,
                                     'title': 'standin',
                                     'type': 'standin'}],
                   'self': {'deprecation': 'standin',
                            'href': 'standin',
                            'hreflang': 'standin',
                            'name': 'standin',
                            'profile': 'standin',
                            'templated': True,
                            'title': 'standin',
                            'type': 'standin'}},
        'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'bankAccounts': [{'cardIds': ['3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'],
                          'cards': [{'enrollmentType': 'bank-feed',
                                     'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                                     'last4digits': 'x',
                                     'network': 'standin',
                                     'subscriptionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}],
                          'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                          'institutionName': 'standin',
                          'mask': 'standin',
                          'name': 'standin',
                          'noLinkReason': 'bulk_card_owns_mask',
                          'type': 'standin'}],
        'completedAt': '2026-01-15T10:00:00Z',
        'createdAt': '2026-01-15T10:00:00Z',
        'filters': {'accountTypes': ['checking'], 'linkCustomizationName': 'standin'},
        'hostedLink': 'standin',
        'id': 'x',
        'lastMintFailure': {'at': '2026-01-15T10:00:00Z',
                            'failedAccountCount': 1,
                            'kind': 'permanent'},
        'lastRejection': {'at': '2026-01-15T10:00:00Z', 'institutionName': 'standin'},
        'linkExpiresAt': '2026-01-15T10:00:00Z',
        'provider': 'plaid',
        'state': 'pending',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b'}
# Read a BankLink from a JSON body as the API sends it (the dict json.loads gives).
bank_link = BankLink.from_dict(body)
assert bank_link is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


