# TransactionMessage


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**links** | [**TransactionMessageLinks**](TransactionMessageLinks.md) |  | 
**id** | **str** | The unique identifier of this transaction message entity. | 
**acceptor** | [**TransactionMessageAcceptor**](TransactionMessageAcceptor.md) |  | 
**account_id** | **str** | The unique identifier of the account related to this entity. | [optional] 
**approval_code** | **str** | Unique code that authorizes a transaction message, sent by the card issuer/issuer-processor when approving a transaction. &#x60;UNKNOWN&#x60; when the network sent no usable code. Always absent on bank-only messages; no card authorization occurred (its absence, together with the &#x60;bank_&#x60;-prefixed transactionReference, is the marker of a bank-only message). | [optional] 
**trace_id** | **str** | The American Express trace identifier for this transaction message. Populated only when &#x60;network&#x60; is &#x60;AMEX&#x60;, where it is the reconciliation handle used to match against Amex settlement data. Amex real-time authorizations are not observed to carry an &#x60;approvalCode&#x60;, so &#x60;traceId&#x60; is the identifier to reconcile on. The value is a numeric string and leading zeros are significant, so treat it as an opaque string and never parse it as a number; its width can vary by Amex feed, so do not assume a fixed length. Null on every other network; Visa and Mastercard authorizations correlate on &#x60;transactionReference&#x60; / &#x60;approvalCode&#x60; instead. Treat null as normal, not as an error. | [optional] 
**discount_amount** | **float** | The issuer-reported discount that the merchant netted from the settled amount. Today this is populated for Corpay fleet fuel coupons on Mastercard SmartData clearings. It is a positive decimal amount in the message&#39;s &#x60;cardholderBillingCurrency&#x60;, in its main unit, not cents. The parent transaction&#39;s &#x60;cardholderBillingSettledAmount&#x60; is grossed up to the pre-discount statement figure, so &#x60;discountAmount&#x60; is informational. Use it to reconcile the settled amount against the receipt or fuel-card statement, which shows the discounted figure. Null on every other message, including authorizations and clearings with no coupon. Treat null as normal, not as an error. | [optional] 
**bank_data** | [**TransactionMessageBankData**](TransactionMessageBankData.md) |  | [optional] 
**card_id** | **str** | The unique identifier of the card related to this entity. Null only for bank-sourced messages from a bank account with no linked cards (the card-less unified feed). | 
**card_type** | **str** | The type of card used in the transaction. The only value is &#x60;virtual&#x60;; &#x60;null&#x60; otherwise. | [optional] 
**cardholder_billing_amount** | **float** | The amount in the currency of the country of issuance. The transactionAmount and cardholderBillingAmount values may differ in case of international transactions. A decimal amount in the currency&#39;s main unit (for example &#x60;45.00&#x60; USD), not cents. | 
**cardholder_billing_currency** | **str** | The currency of the country of issuance following ISO 4217 alpha-3 format. | 
**created_date_time** | **datetime** | Date and time when this resource was created, in UTC, following ISO 8601 format. | 
**date_time** | **datetime** | The timestamp of the transaction message (e.g. authorization, movement of funds, etc) following ISO 8601 format. The timezone depends on the card network: - **Visa/Amex**: UTC (suffixed with &#x60;Z&#x60;) - **Mastercard**: Local time zone of the merchant/acquirer (no &#x60;Z&#x60; suffix, timezone offset not included)  The presence or absence of the &#x60;Z&#x60; suffix indicates whether the value is UTC or local time.  Some messages carry an end-of-day value rather than the moment they happened: - **Mastercard clearings** (&#x60;FINL_ADVC&#x60;): the settlement date at &#x60;23:59:59&#x60; (no &#x60;Z&#x60;). - **Visa clearings** (&#x60;FINL_ADVC&#x60;): the settlement date at &#x60;23:59:59Z&#x60;. - **Visa refunds** (&#x60;FINL_ADVC&#x60; with a negative &#x60;transactionAmount&#x60;): &#x60;23:59:59Z&#x60; on the UTC day Astrada received them. - **Amex clearings**: the business date at &#x60;23:59:59Z&#x60;.  Visa reversals (&#x60;AUTH_ADVC&#x60; with a negative &#x60;transactionAmount&#x60;) and Visa &#x60;FINL_REQU&#x60; messages carry the time they happened.  For the date of the purchase itself, use the transaction&#39;s &#x60;transactionOccurrenceDate&#x60;.  | 
**message_type** | **str** (`astrada.MessageType`) | The type of operation this transaction message represents. [Learn More](https://docs.astrada.co/docs/transaction-message) | 
**network** | **str** (`astrada.TransactionNetwork`) | The rail that processed this payment. &#x60;OPEN_BANKING&#x60; marks a message built from a bank posting whose card network isn&#39;t known (the concrete provider is in &#x60;bankData.provider&#x60;). Not every bank-built message carries it; see [Bank-only transactions](https://docs.astrada.co/docs/bank-linking-webhooks-and-events#bank-only-transactions). | 
**subaccount_id** | **str** | The unique identifier of the subaccount related to this entity. | 
**result** | **str** (`astrada.TransactionMessageResult`) | The issuer&#39;s decision on whether the transaction message is authorized. | 
**transaction_amount** | **float** | The amount of the transaction message in the currency it was charged in. In the case of international transactions, the transactionAmount and cardholderBillingAmount may differ due to being in different currencies. A decimal amount in the currency&#39;s main unit (for example &#x60;45.00&#x60; USD), not cents. | 
**transaction_currency** | **str** | The currency in which the transaction took place following ISO 4217 alpha-3 format. | 
**transaction_reference** | **str** | Identification of the Transaction that has to be unique for a time period. | 
**transaction_type** | **str** (`astrada.TransactionType`) | Types provide additional information about the transaction message, describing the effect that it had on the customer account and the type of accounts affected. [Learn More](https://docs.astrada.co/docs/transaction-message) | 
**transmission_date_time** | **datetime** | The timestamp of when the transaction message was received by the data source (i.e. Mastercard or Visa), in UTC, following ISO 8601 format. | 

## Example

```python
from astrada.models.transaction_message import TransactionMessage

body = {'_links': {'raw': {'deprecation': 'standin',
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
        'acceptor': {'acquirerId': 'standin',
                     'city': 'standin',
                     'country': 'standin',
                     'id': 'standin',
                     'mcc': 'standin',
                     'name': 'standin',
                     'state': 'standin'},
        'accountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'approvalCode': 'standin',
        'bankData': {'bankTransactionId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
                     'personalFinanceCategory': {'detailed': 'standin', 'primary': 'standin'},
                     'provider': 'plaid'},
        'cardId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'cardType': 'standin',
        'cardholderBillingAmount': 1.0,
        'cardholderBillingCurrency': 'standin',
        'createdDateTime': '2026-01-15T10:00:00Z',
        'dateTime': '2026-01-15T10:00:00Z',
        'discountAmount': 0.64,
        'id': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'messageType': 'AUTH_ADVC',
        'network': 'VISA',
        'result': 'APPROVED',
        'subaccountId': '3f2b8c1e-6a4d-4e2f-9b7a-1c5d8e9f0a2b',
        'traceId': '000123456789',
        'transactionAmount': 1.0,
        'transactionCurrency': 'standin',
        'transactionReference': 'standin',
        'transactionType': 'DEBIT_01',
        'transmissionDateTime': '2026-01-15T10:00:00Z'}
# Read a TransactionMessage from a JSON body as the API sends it (the dict json.loads gives).
transaction_message = TransactionMessage.from_dict(body)
assert transaction_message is not None
# Write it back as JSON values: a null stays null and a missing field stays missing.
print(transaction_message.to_json())
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


