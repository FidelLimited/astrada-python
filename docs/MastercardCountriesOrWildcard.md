# MastercardCountriesOrWildcard

Either an array of ISO 3166 alpha-3 country codes (the contracted regional areas for Mastercard), each listed once, or the string `\"*\"`, which inherits all countries from the parent account's MASTERCARD capabilities.  Accepted codes: `USA`, `CAN`, `GBR`, `IRL`, `SWE`, `DEU`, `NLD`, `DNK`, `ITA`, `POL`, `FIN`, `BEL`, `ESP`, `FRA`, `PRT`, `AUT`, `GRC`, `MLT`, `NOR`, `CHE`, `ISR`, `AUS`, `NZL`, `SGP`. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------

## Example

```python
from astrada.models.mastercard_countries_or_wildcard import MastercardCountriesOrWildcard

# A field of this type holds the value itself: one of List[str], str.
value: MastercardCountriesOrWildcard = "*"
print(value)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


