# coding: utf-8
"""Written by scripts/sandbox-routes.mjs from the sandbox-only API definition; do not edit."""

from typing import List, Tuple

from astrada._path_template import PathTemplate

SANDBOX_ROUTES: List[Tuple[str, PathTemplate]] = [
    ("DELETE", PathTemplate("/card-subscriptions/{subscriptionId}")),
    ("DELETE", PathTemplate("/network-bulk-feeds/{networkBulkFeedId}")),
    ("POST", PathTemplate("/simulate/ingestion/amex-gl")),
    ("POST", PathTemplate("/simulate/ingestion/smartdata")),
    ("POST", PathTemplate("/simulate/ingestion/vbds")),
    ("POST", PathTemplate("/simulate/ingestion/vcf")),
    ("POST", PathTemplate("/simulate/transaction/scenario")),
    ("POST", PathTemplate("/simulate/transactions/{transactionId}")),
    ("POST", PathTemplate("/simulate/transactions")),
    ("DELETE", PathTemplate("/subaccounts/{subaccountId}")),
]
"""The sandbox-only operations: method and path template (literal text in lower case), for the
decoded, lower-case path."""
