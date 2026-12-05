"""Recipe 6: page through a subaccount's transactions and read each one's messages.

A transaction is the summary (status, amounts, merchant). Its messages are what the card
network sent: the authorization, then the clearing, a reversal or a refund. This reads every
transaction of a subaccount, page by page (newest first: `order="desc"`, by `createdAt`), and
for each one fetches the messages its `_links.messages` lists, in the order Astrada recorded
them (`createdDateTime`).

A message's `dateTime` is the network's own value: Mastercard sends the merchant's local time
with no time zone, and clearings often carry 23:59:59 on their date. In Python `date_time` is a
datetime with no tzinfo for those; use the transaction's transaction_occurrence_date for the day
of the purchase.

Scopes: transactions:read, transaction-messages:read.
Environment: sandbox or production.

Run it:  python examples/06-transactions-and-messages.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET, ASTRADA_ENVIRONMENT
         (sandbox or production, default sandbox), ASTRADA_SUBACCOUNT_ID, and optionally
         MAX_TRANSACTIONS (default 20).
"""

import itertools
import os
from dataclasses import dataclass
from typing import Iterator, List, Optional

import astrada


# cookbook:start message-ids
@dataclass
class TransactionWithMessages:
    """One transaction and its messages."""

    transaction: astrada.Transaction
    messages: List[astrada.TransactionMessage]


def message_id_of(link: astrada.Link) -> str:
    """The message id at the end of a link. (A link sent as a bare path is read as its href.)"""
    href = link.href or ""
    message_id = next((part for part in reversed(href.split("?")[0].split("/")) if part), None)
    if not message_id:
        raise ValueError("No message id in link %r" % href)
    return message_id


# cookbook:end message-ids
# cookbook:start transactions-with-messages
def transactions_with_messages(
    client: astrada.Astrada, subaccount_id: str, max_transactions: Optional[int] = None
) -> Iterator[TransactionWithMessages]:
    """Yields each transaction of the subaccount with its messages. Pages are fetched as you read:
    stop the loop and no more pages are read. `max_transactions` caps the total."""
    transactions = client.transactions.list_all(subaccount_id=subaccount_id, order="desc", limit=50)
    for transaction in itertools.islice(transactions, max_transactions):
        # One call per message, one at a time, which stays well clear of rate limits.
        messages = [client.transaction_messages.get(message_id_of(link))
                    for link in transaction.links.messages or []]
        messages.sort(key=lambda message: message.created_date_time)
        yield TransactionWithMessages(transaction, messages)
# cookbook:end transactions-with-messages


def client_from_env() -> astrada.Astrada:
    environment = os.environ.get("ASTRADA_ENVIRONMENT", "sandbox")
    if environment not in ("sandbox", "production"):
        raise SystemExit("ASTRADA_ENVIRONMENT must be sandbox or production")
    # Reads ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID and ASTRADA_CLIENT_SECRET.
    return astrada.Astrada(environment=environment)


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit("Set %s" % name)
    return value


def main() -> None:
    maximum = int(os.environ.get("MAX_TRANSACTIONS", "20"))
    with client_from_env() as client:
        # cookbook:start message-times
        for item in transactions_with_messages(client, require_env("ASTRADA_SUBACCOUNT_ID"), maximum):
            t = item.transaction
            print(t.transaction_occurrence_date, t.status, t.transaction_hold_amount,
                  t.transaction_currency, t.descriptor)
            for message in item.messages:
                when = message.date_time
                shown = when.isoformat() if when.tzinfo else "%s (local time)" % when.isoformat()
                print("  ", message.message_type, message.result, message.transaction_amount, shown)
        # cookbook:end message-times


if __name__ == "__main__":
    main()
