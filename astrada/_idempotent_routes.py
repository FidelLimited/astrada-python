# coding: utf-8
"""Written by scripts/idempotent_routes.py from the API definitions; do not edit.

The operations that declare an ``Idempotency-Key`` header, per API (the package whose ApiClient
sends its calls): astrada/_idempotency.py sends a key on them and retries them under that key.
"""

import re
from typing import Dict, List, Pattern, Tuple

IDEMPOTENT_ROUTES: Dict[str, List[Tuple[str, Pattern[str]]]] = {
    "astrada": [
        ("POST", re.compile(r"^/enrollment\-links$")),  # /enrollment-links
        ("POST", re.compile(r"^/network\-bulk\-confirmations$")),  # /network-bulk-confirmations
        ("POST", re.compile(r"^/network\-bulk\-enrollments$")),  # /network-bulk-enrollments
        ("POST", re.compile(r"^/network\-bulk\-feeds$")),  # /network-bulk-feeds
        ("POST", re.compile(r"^/subaccounts$")),  # /subaccounts
        ("POST", re.compile(r"^/subaccounts/[^/]+/team\-link$")),  # /subaccounts/{subaccountId}/team-link
        ("POST", re.compile(r"^/webhooks$")),  # /webhooks
    ],
    "astrada.banking": [
    ],
}
