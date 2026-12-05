"""Recipe 3: give each of your customers their own subaccount.

Cards, transactions and webhooks belong to a subaccount, so one subaccount per end customer
keeps each customer's data apart. This finds the customer's subaccount, or makes it on first
use, and can be called again and again with the same customer: it never makes a second one.

How it stays at one subaccount per customer:
- Your database maps your customer reference to the subaccount id. That is checked first.
- The subaccount's name is your customer reference. If a run made the subaccount but stopped
  before saving the mapping, the next run finds it by name instead of making another. The
  subaccount list has no name filter, so that search reads every subaccount: it runs only
  when the mapping is missing.
- The mapping is saved last, after `prepare` (register the webhook there: recipe 2), so a
  subaccount in your database always has its webhook.
- Two calls for the same new customer at the same moment could each make one. Hold a lock on
  the customer in your database around this call (a row lock, or a unique pending row).

Astrada checks access per account, not per subaccount: your API client can read every
subaccount. Before you act for a signed-in user, check in your own database that the
subaccount is theirs (recipe 4 does).

Scopes: subaccounts:read, subaccounts:write (and webhooks:read, webhooks:write for recipe 2).
Environment: sandbox or production.

Run it:  python examples/03-subaccount-per-customer.py
Needs:   ASTRADA_ACCOUNT_ID, ASTRADA_CLIENT_ID, ASTRADA_CLIENT_SECRET, ASTRADA_ENVIRONMENT
         (sandbox or production, default sandbox), CUSTOMER_REFERENCE (your own id for the
         customer, such as northwind-travel).
"""

import os
from typing import Callable, Dict, Optional, Protocol

import astrada


# cookbook:start directory
class CustomerDirectory(Protocol):
    """Your table of customer reference to subaccount id."""

    def subaccount_for(self, customer_reference: str) -> Optional[str]: ...

    def save_subaccount(self, customer_reference: str, subaccount_id: str) -> None: ...


# cookbook:end directory
# cookbook:start subaccount-for-customer
def subaccount_for_customer(
    client: astrada.Astrada,
    directory: CustomerDirectory,
    customer_reference: str,
    prepare: Callable[[str], None] = lambda subaccount_id: None,
) -> str:
    """Returns the customer's subaccount id, making the subaccount the first time."""
    saved = directory.subaccount_for(customer_reference)
    if saved is not None:
        return saved

    # Not in your database: an earlier run may have made it and stopped before saving.
    subaccount: Optional[astrada.Subaccount] = None
    for candidate in client.subaccounts.list_all(limit=50):
        if candidate.name == customer_reference:
            subaccount = candidate
            break  # stops reading pages

    if subaccount is None:
        # The SDK retries this create under one Idempotency-Key, so a lost answer does not make two.
        subaccount = client.subaccounts.create({
            "name": customer_reference,
            # "*" takes every country your account is set up for on that network. List only the
            # networks your account has: add "AMEX": {"countries": "*"} if Amex is set up for it.
            "configurations": {
                "VISA": {"countries": "*"},
                "MASTERCARD": {"countries": "*"},
            },
        })

    prepare(str(subaccount.id))
    directory.save_subaccount(customer_reference, str(subaccount.id))
    return str(subaccount.id)
# cookbook:end subaccount-for-customer


class DemoDirectory:
    """In memory for the demo: a second run finds the subaccount by name. Use your database."""

    def __init__(self) -> None:
        self.mapping: Dict[str, str] = {}

    def subaccount_for(self, customer_reference: str) -> Optional[str]:
        return self.mapping.get(customer_reference)

    def save_subaccount(self, customer_reference: str, subaccount_id: str) -> None:
        self.mapping[customer_reference] = subaccount_id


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
        subaccount_id = subaccount_for_customer(
            client, DemoDirectory(), require_env("CUSTOMER_REFERENCE"),
            lambda created: print("register the webhook for", created,
                                  "here (recipe 2: ensure_webhook)"))
    print("subaccount", subaccount_id)


if __name__ == "__main__":
    main()
