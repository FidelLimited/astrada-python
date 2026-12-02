# BankLinkConsent

The bank-link consent record. The Unified Enrollment SDK sets it on channel `sdk-unified`, naming the Astrada consent text of the bank-connect screen the person saw. Integrators do not send it. Astrada relays it to each card subscription the bank link creates, where it is recorded and never refused. A consent without `textVersionId` is accepted but not kept. A consent that does not pass these checks is dropped, never refused; the request still succeeds. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**channel** | **str** (`astrada.ConsentChannel`) | Always &#x60;sdk-unified&#x60;. | 
**text_version_id** | **str** | The id of the bank-connect consent text the SDK showed, such as &#x60;sdk-unified:bank-consent.plaid.bank.en@v1&#x60;. | [optional] 
**text_hash** | **str** | &#x60;sha256:&#x60; and the lowercase hex SHA-256 of the text named by &#x60;textVersionId&#x60;, compared with the registered text when sent. | [optional] 
**customer_terms_version_id** | **str** | The id of the Astrada terms text the SDK showed. | [optional] 
**customer_terms_hash** | **str** | &#x60;sha256:&#x60; and the lowercase hex SHA-256 of the terms text named by &#x60;customerTermsVersionId&#x60;. | [optional] 
**sdk_version** | **str** | The SDK release that collected the consent. | [optional] 
**variables** | **Dict[str, str]** | &#x60;companyName&#x60; and &#x60;providerName&#x60;, as the screen showed them. For a Plaid link, Astrada adds &#x60;plaidLinkSessionId&#x60; when it relays the record.  | [optional] 

## Example

```python
from astrada.banking.models.bank_link_consent import BankLinkConsent

body = {'channel': 'sdk-unified',
        'customerTermsHash': 'x',
        'customerTermsVersionId': 'x',
        'sdkVersion': 'x',
        'textHash': 'x',
        'textVersionId': 'x',
        'variables': {}}
# Read a BankLinkConsent from a JSON body as the API sends it (the dict json.loads gives).
bank_link_consent = BankLinkConsent.from_dict(body)
assert bank_link_consent is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_link_consent.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


