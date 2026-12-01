# BankingError

The error body of the Banking API: plain JSON with `statusCode` and `message`. The card APIs use a different body (`title` and `detail`). Branch on `code` where a refusal carries one; `message` is text for people.  One exception: a `401` for a missing or invalid token comes from the gateway, before the request reaches the Banking API, and carries `title` and `detail` like the card APIs. A token that passes the gateway but is refused by the Banking API gets a `401` in this format. 

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**status_code** | **int** | The HTTP status code of the answer, repeated in the body. | 
**message** | **str** | What went wrong, in words. Some messages carry ids or states, so do not parse it. | 
**code** | **str** | A stable name for the refusal, such as &#x60;SUBACCOUNT_NOT_FOUND&#x60;. Present on some refusals only. | [optional] 
**error** | **str** | The name of the HTTP status, such as &#x60;Not Found&#x60;. Present on some refusals only. | [optional] 
**reason** | **str** | Why the refusal happened, on the refusals that name one. For example, &#x60;BANK_ENROLLMENT_DISABLED&#x60; carries &#x60;network-not-allowed&#x60; when the account&#39;s setting does not allow a bank link for that card network. | [optional] 
**errors** | **List[object]** | The validation problems, on a &#x60;400&#x60; for a request that did not pass validation. Each item has a &#x60;path&#x60;, the place of the field in the request; its other fields come from the validation library and can change. | [optional] 

## Example

```python
from astrada.banking.models.banking_error import BankingError

body = {'code': 'SUBACCOUNT_NOT_FOUND',
        'error': 'Not Found',
        'errors': [{}],
        'message': 'Subaccount not found for this account',
        'reason': 'network-not-allowed',
        'statusCode': 404}
# Read a BankingError from a JSON body as the API sends it (the dict json.loads gives).
banking_error = BankingError.from_dict(body)
assert banking_error is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(banking_error.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


