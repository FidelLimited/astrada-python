# coding: utf-8
"""Written by scripts/idempotent_routes.py from the API definitions; do not edit.

The operations that declare an ``Idempotency-Key`` header, per API (the package whose ApiClient
sends its calls): astrada/_idempotency.py sends a key on them and retries them under that key.
"""

import re
from typing import Dict, List, Pattern, Tuple

IDEMPOTENT_ROUTES: Dict[str, List[Tuple[str, Pattern[str]]]] = {
    "astrada": [
    ],
    "astrada.banking": [
    ],
}
