# Banking API methods

`client.<group>.api.<method>` on an `astrada.Astrada` client: the generated method under each
namespace. The short names (`client.bank_links.sync` and the rest) are in the main README's Reference. The 2.x path
`client.banking.<group>.<method>` still works, but it is deprecated and warns with a `DeprecationWarning`. API version 2024-02-28.

| Method | HTTP request | |
|---|---|---|
| [`client.bank_accounts.api.backfill_bank_account`](BankAccountsApi.md#backfill_bank_account) | `POST /bank-accounts/{bankAccountId}/backfill` | Needs banking:admin |
| [`client.bank_accounts.api.delete_bank_account`](BankAccountsApi.md#delete_bank_account) | `DELETE /bank-accounts/{bankAccountId}` | Needs banking:admin |
| [`client.bank_accounts.api.get_bank_account`](BankAccountsApi.md#get_bank_account) | `GET /bank-accounts/{bankAccountId}` |
| [`client.bank_accounts.api.link_enrolled_cards`](BankAccountsApi.md#link_enrolled_cards) | `POST /bank-accounts/link-enrolled-cards` |
| [`client.bank_accounts.api.list_bank_accounts`](BankAccountsApi.md#list_bank_accounts) | `GET /bank-accounts` |
| [`client.bank_accounts.api.refresh_bank_account`](BankAccountsApi.md#refresh_bank_account) | `POST /bank-accounts/{bankAccountId}/refresh` |
| [`client.bank_accounts.api.refresh_bank_account_transactions`](BankAccountsApi.md#refresh_bank_account_transactions) | `POST /bank-accounts/{bankAccountId}/transactions/refresh` | Needs banking:admin |
| [`client.bank_accounts.api.run_bank_account_maintenance`](BankAccountsApi.md#run_bank_account_maintenance) | `POST /bank-accounts/maintenance` | Needs banking:admin |
| [`client.bank_accounts.api.update_bank_account`](BankAccountsApi.md#update_bank_account) | `PATCH /bank-accounts/{bankAccountId}` |
| [`client.bank_links.api.create_bank_link`](BankLinksApi.md#create_bank_link) | `POST /bank-links` |
| [`client.bank_links.api.delete_bank_link`](BankLinksApi.md#delete_bank_link) | `DELETE /bank-links/{bankLinkId}` | Needs banking:admin |
| [`client.bank_links.api.get_bank_link`](BankLinksApi.md#get_bank_link) | `GET /bank-links/{bankLinkId}` |
| [`client.bank_links.api.list_bank_links`](BankLinksApi.md#list_bank_links) | `GET /bank-links` |
| [`client.bank_links.api.sync_bank_link`](BankLinksApi.md#sync_bank_link) | `POST /bank-links/{bankLinkId}/sync` | Needs banking:admin |
| [`client.bank_links.api.update_bank_link`](BankLinksApi.md#update_bank_link) | `PATCH /bank-links/{bankLinkId}` |
| [`client.bank_subscriptions.api.get_bank_subscription`](BankSubscriptionsApi.md#get_bank_subscription) | `GET /bank-subscriptions/{bankSubscriptionId}` | Needs banking:admin |
| [`client.bank_subscriptions.api.get_bank_subscription_by_connection`](BankSubscriptionsApi.md#get_bank_subscription_by_connection) | `GET /bank-subscriptions/by-connection/{connectionId}` | Needs banking:admin |
| [`client.bank_subscriptions.api.list_bank_subscriptions`](BankSubscriptionsApi.md#list_bank_subscriptions) | `GET /bank-subscriptions` | Needs banking:admin |
| [`client.bank_transactions.api.get_bank_transaction`](BankTransactionsApi.md#get_bank_transaction) | `GET /bank-transactions/{subaccountId}/{transactionId}` |
| [`client.bank_transactions.api.list_bank_transactions`](BankTransactionsApi.md#list_bank_transactions) | `GET /bank-transactions/{subaccountId}` |
| [`client.bank_transactions.api.trigger_bank_transaction_webhooks`](BankTransactionsApi.md#trigger_bank_transaction_webhooks) | `POST /bank-transactions/{subaccountId}/webhooks` | Needs banking:admin |
| [`client.transaction_matches.api.get_transaction_match`](TransactionMatchesApi.md#get_transaction_match) | `GET /transaction-matches/{subaccountId}/{transactionMatchId}` |
| [`client.transaction_matches.api.list_transaction_matches`](TransactionMatchesApi.md#list_transaction_matches) | `GET /transaction-matches/{subaccountId}` |

