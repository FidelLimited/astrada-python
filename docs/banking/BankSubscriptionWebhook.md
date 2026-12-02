# BankSubscriptionWebhook

Webhook configuration for this subscription.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**url** | **str** | The URL where webhook events will be delivered. | 
**status** | **str** (`astrada.BankSubscriptionWebhookStatus`) | The current status of the webhook configuration. - &#x60;pending&#x60;: The webhook URL has been set but not yet confirmed by the provider. - &#x60;confirmed&#x60;: The provider has acknowledged the webhook URL. - &#x60;none&#x60;: No webhook URL has been configured.  | 

## Example

```python
from astrada.banking.models.bank_subscription_webhook import BankSubscriptionWebhook

body = {'status': 'pending', 'url': 'standin'}
# Read a BankSubscriptionWebhook from a JSON body as the API sends it (the dict json.loads gives).
bank_subscription_webhook = BankSubscriptionWebhook.from_dict(body)
assert bank_subscription_webhook is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(bank_subscription_webhook.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


