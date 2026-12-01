# BinLookupWarning

A note about the answer, with a code to branch on.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | A stable code for programs to branch on. New codes may be added; ignore codes you don&#39;t recognize.  | 
**message** | **str** | A human-readable explanation. The wording may change. | 

## Example

```python
from astrada.models.bin_lookup_warning import BinLookupWarning

body = {'code': 'ISSUER_COUNTRY_NOT_CONFIRMED',
        'message': 'These digits match card ranges in more than one country. Send up to 11 digits of '
                   'the card number for a precise issuer country.'}
# Read a BinLookupWarning from a JSON body as the API sends it (the dict json.loads gives).
bin_lookup_warning = BinLookupWarning.from_dict(body)
assert bin_lookup_warning is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bin_lookup_warning.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


