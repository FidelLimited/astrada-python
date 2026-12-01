# AmexCountriesOrWildcard

Either an array of ISO 3166 alpha-3 country codes (the contracted regional areas for American Express), each listed once, or the string `\"*\"`, which inherits all countries from the parent account's AMEX capabilities.  Accepted codes: `USA`, `CAN`, `GBR`, `ITA`, `SWE`, `AUS`, `NZL`. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------

## Example

```python
from astrada.models.amex_countries_or_wildcard import AmexCountriesOrWildcard

# A field of this type holds the value itself: one of List[str], str.
value: AmexCountriesOrWildcard = "*"
print(value)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


