# BankSubscription


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **str** | The unique identifier of the bank subscription. | 
**account_id** | **str** | The unique identifier of the account that owns this subscription. | 
**subaccount_id** | **str** | The unique identifier of the subaccount associated with this subscription. | 
**connection_id** | **str** | The provider&#39;s unique connection identifier (e.g. Plaid item ID). | 
**provider** | **str** (`astrada.BankSubscriptionProvider`) | The banking data provider for this subscription. - &#x60;PLAID&#x60;: Connected through Plaid. - &#x60;MASTERCARD_US&#x60;: Connected through Mastercard Open Finance US. Sandbox only. - &#x60;MASTERCARD_EU&#x60;: Connected through Mastercard Open Finance Europe. Sandbox only.  | 
**institution_name** | **str** | The name of the connected financial institution. | 
**state** | **str** (`astrada.BankSubscriptionState`) | Current state of the subscription. - &#x60;active&#x60;: The connection is functioning normally. - &#x60;error&#x60;: The connection has encountered an error. - &#x60;auth_required&#x60;: The connection requires user re-authentication. - &#x60;disconnected&#x60;: The connection has been disconnected.  | 
**webhook** | [**BankSubscriptionWebhook**](BankSubscriptionWebhook.md) |  | 
**sync_cursor** | **str** | The current transaction sync cursor for this subscription. | 
**last_synced_at** | **datetime** | Last successful sync of this connection, in UTC, following ISO 8601 format. Null until the first sync. | [optional] 
**auth_error_first_seen_at** | **datetime** | When a sync first found that the bank needs the user to sign in again, in UTC, following ISO 8601 format. Null when no such error is open. | [optional] 
**institution_last_checked_at** | **datetime** | When the bank data provider last reached the bank for this connection, in UTC, following ISO 8601 format. Null when the provider gives no such time. | [optional] 
**institution_last_failed_at** | **datetime** | When the bank data provider last failed to reach the bank for this connection, in UTC, following ISO 8601 format. Null when the provider gives no such time. | [optional] 
**institution_health** | [**BankSubscriptionInstitutionHealth**](BankSubscriptionInstitutionHealth.md) |  | [optional] 
**created_at** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**updated_at** | **datetime** | Date and time when this resource was last updated, in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.banking.models.bank_subscription import BankSubscription

body = {'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'authErrorFirstSeenAt': '2026-01-15T10:00:00Z',
        'connectionId': 'standin',
        'createdAt': '2026-01-15T10:00:00Z',
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'institutionHealth': {'errorInstitution': 1.0,
                              'errorProvider': 1.0,
                              'incidents': [{'endedAt': 'standin',
                                             'startedAt': 'standin',
                                             'status': 'standin',
                                             'title': 'standin',
                                             'update': 'standin'}],
                              'observedAt': '2026-01-15T10:00:00Z',
                              'refreshInterval': 'NORMAL',
                              'success': 1.0},
        'institutionLastCheckedAt': '2026-01-15T10:00:00Z',
        'institutionLastFailedAt': '2026-01-15T10:00:00Z',
        'institutionName': 'standin',
        'lastSyncedAt': '2026-01-15T10:00:00Z',
        'provider': 'PLAID',
        'state': 'active',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'syncCursor': 'standin',
        'updatedAt': '2026-01-15T10:00:00Z',
        'webhook': {'status': 'pending', 'url': 'standin'}}
# Read a BankSubscription from a JSON body as the API sends it (the dict json.loads gives).
bank_subscription = BankSubscription.from_dict(body)
assert bank_subscription is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_subscription.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


