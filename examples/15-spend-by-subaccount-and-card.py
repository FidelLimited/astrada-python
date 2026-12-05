"""Recipe 15: spend over a date range, by subaccount and by card.

Totals per currency, never added across currencies, with settled spend and pending spend
kept apart. Amounts are the card's billing amounts (`cardholderBilling*`, in
`cardholderBillingCurrency`): what the cardholder's statement shows, whatever currency the
merchant charged in.

Which transactions count, and why (from the transaction schema and the use-cases guide):
- Settled spend is each transaction's `cardholderBillingSettledAmount`. Astrada keeps that amount
  up to date as clearings, reversals and refunds arrive, so adding it up nets them: a refund
  counts against spend, and a reversed hold counts nothing. A `SETTLED` transaction is final.
- Pending spend is the `cardholderBillingHoldAmount` of `PENDING` transactions only: money on
  hold, not yet charged, kept apart because it can still change or go away. A pending refund
  holds a negative amount, so it lowers pending spend.
- `DECLINED` transactions count nothing. `VOIDED` ones count nothing now (their hold is released),
  but VOIDED is not final: a clearing can still arrive and move the transaction to SETTLED,
  so run the report again later rather than treating a past one as closed.
- A status newer than this code counts its settled amount, like any other non-declined one.

Filters: the transaction list filters by `subaccountId` and `cardId` (used here), and sorts by
`createdAt` (`order`), but has no date filter. So the date range is applied here, to
`transactionOccurrenceDate` (the network's date of the transaction; Mastercard sends its
settlement date, which can be a day after the purchase), and the reading stops once
transactions were created more than `lookback_days` before `start`, newest first. A transaction
can be created before its occurrence date (an authorization that settles later), so keep a
margin; pass `lookback_days=None` to read every transaction.

Money: each amount is turned into a Decimal (from its text, so 0.1 stays 0.1) and added as
Decimals; the totals are exact.

Scopes: transactions:read.
Environment: sandbox or production.

Run it:  python examples/15-spend-by-subaccount-and-card.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET, ASTRADA_ENVIRONMENT
         (sandbox or production, default sandbox), ASTRADA_SUBACCOUNT_IDS (comma-separated),
         SPEND_FROM and SPEND_TO (YYYY-MM-DD, both days included).
"""

import os
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Dict, List, Optional, Union

import astrada


# cookbook:start report-types
@dataclass
class SpendTotals:
    """The spend of one group in one currency."""

    settled: Decimal = Decimal(0)
    # Pending spend: holds of PENDING transactions.
    pending: Decimal = Decimal(0)
    # The transactions counted.
    transactions: int = 0


SpendByGroup = Dict[str, Dict[str, SpendTotals]]
"""Totals by group id, then by currency."""


@dataclass
class SpendReport:
    by_subaccount: SpendByGroup = field(default_factory=dict)
    # By card id; bank-sourced transactions with no card are under NO_CARD.
    by_card: SpendByGroup = field(default_factory=dict)


NO_CARD = "no-card"


# cookbook:end report-types
# cookbook:start totals
def money(amount: Union[float, int]) -> Decimal:
    """An API amount as a Decimal, from its text (0.1 stays 0.1)."""
    return Decimal(str(amount))


def add(group: Dict[str, SpendTotals], transaction: astrada.Transaction) -> None:
    totals = group.setdefault(transaction.cardholder_billing_currency, SpendTotals())
    totals.settled += money(transaction.cardholder_billing_settled_amount)
    if transaction.status == "PENDING":
        totals.pending += money(transaction.cardholder_billing_hold_amount)
    totals.transactions += 1


# cookbook:end totals
# cookbook:start spend-report
def spend_report(
    client: astrada.Astrada,
    subaccount_ids: List[str],
    start: date,
    end: date,
    card_id: Optional[str] = None,
    lookback_days: Optional[int] = 31,
) -> SpendReport:
    """Spend of each subaccount, and of each card in them, from `start` to `end` (both included).
    `card_id` keeps one card's transactions (the list's `cardId` filter)."""
    stop_before = (None if lookback_days is None else
                   datetime.combine(start, time(0), timezone.utc) - timedelta(days=lookback_days))
    report = SpendReport()
    for subaccount_id in subaccount_ids:
        by_subaccount = report.by_subaccount.setdefault(subaccount_id, {})
        for transaction in client.transactions.list_all(
                subaccount_id=subaccount_id, card_id=card_id, order="desc", limit=100):
            if stop_before is not None and transaction.created_at < stop_before:
                break  # stops reading pages
            day = transaction.transaction_occurrence_date or transaction.created_at.date()
            if day < start or day > end:
                continue
            if transaction.status == "DECLINED":
                continue
            add(by_subaccount, transaction)
            card = str(transaction.card_id) if transaction.card_id else NO_CARD
            add(report.by_card.setdefault(card, {}), transaction)
    return report
# cookbook:end spend-report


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
    with client_from_env() as client:
        report = spend_report(client, require_env("ASTRADA_SUBACCOUNT_IDS").split(","),
                              date.fromisoformat(require_env("SPEND_FROM")),
                              date.fromisoformat(require_env("SPEND_TO")))
    for title, groups in (("subaccount", report.by_subaccount), ("card", report.by_card)):
        for group_id, currencies in groups.items():
            for currency, totals in currencies.items():
                print(title, group_id, "settled", currency, totals.settled, "pending", currency,
                      totals.pending, "(%d transactions)" % totals.transactions)


if __name__ == "__main__":
    main()
