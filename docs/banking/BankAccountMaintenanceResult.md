# BankAccountMaintenanceResult


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**linked** | **Dict[str, List[str]]** | bankAccountId -&gt; cardIds linked in THIS run. | 
**minted** | [**Dict[str, BankAccountMaintenanceResultMintedValue]**](BankAccountMaintenanceResultMintedValue.md) | Present whenever &#x60;mint: true&#x60; was sent (&#x60;{}&#x60; when nothing was minted). bankAccountId -&gt; the card minted for it in THIS run. &#x60;linkedHere&#x60; is false when the card is held by a sibling account instead (a re-link of the same bank; the background re-home converges it).  | [optional] 
**skipped** | **Dict[str, str]** | Present whenever &#x60;mint: true&#x60; was sent (&#x60;{}&#x60; when nothing was skipped). bankAccountId -&gt; why the mint pass did not mint for it: &#x60;already_materialized&#x60; (the account already holds a minted card), &#x60;existing_enrolled_card&#x60; (its last 4 belongs to a card the customer enrolled directly) or &#x60;no_institution_id&#x60; (the connection never recorded its institution).  | [optional] 
**failures** | **Dict[str, str]** | Present whenever &#x60;mint: true&#x60; was sent (&#x60;{}&#x60; when no mint failed). bankAccountId -&gt; the failure. The pass is idempotent, so the request can simply be repeated.  | [optional] 
**junction_last4** | [**BankAccountMaintenanceResultJunctionLast4**](BankAccountMaintenanceResultJunctionLast4.md) |  | [optional] 
**cardholder_cards** | [**BankAccountMaintenanceResultCardholderCards**](BankAccountMaintenanceResultCardholderCards.md) |  | [optional] 

## Example

```python
from astrada.banking.models.bank_account_maintenance_result import BankAccountMaintenanceResult

body = {'cardholderCards': {'accounts': 1,
                            'created': 1,
                            'directoryUnavailable': True,
                            'enabled': True,
                            'failed': 1,
                            'linkedEnrolled': 1,
                            'named': 1,
                            'relinked': 1,
                            'routeEnabled': True,
                            'skipped': {},
                            'suffixesSeen': 1},
        'failures': {},
        'junctionLast4': {'directoryUnavailable': True, 'rowsUnresolved': 1, 'rowsUpdated': 1},
        'linked': {},
        'minted': {},
        'skipped': {}}
# Read a BankAccountMaintenanceResult from a JSON body as the API sends it (the dict json.loads gives).
bank_account_maintenance_result = BankAccountMaintenanceResult.from_dict(body)
assert bank_account_maintenance_result is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_account_maintenance_result.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


