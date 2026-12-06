# coding: utf-8
"""Written by scripts/idempotent_routes.py from the API definitions; do not edit.

The operations that declare an ``Idempotency-Key`` header, per API (the package whose ApiClient
sends its calls): astrada/_idempotency.py sends a key on them and retries them under that key.
"""

from typing import Dict, List, Tuple

from astrada._path_template import PathTemplate

IDEMPOTENT_ROUTES: Dict[str, List[Tuple[str, PathTemplate]]] = {
    "astrada": [
        ("POST", PathTemplate("/enrollment-links")),
        ("POST", PathTemplate("/network-bulk-confirmations")),
        ("POST", PathTemplate("/network-bulk-enrollments")),
        ("POST", PathTemplate("/network-bulk-feeds")),
        ("POST", PathTemplate("/subaccounts")),
        ("POST", PathTemplate("/subaccounts/{subaccountId}/team-link")),
        ("POST", PathTemplate("/webhooks")),
    ],
    "astrada.banking": [
    ],
}
