# coding: utf-8
"""The ``x-correlation-id`` header. Hand-written; not generated.

Every call sends ``x-correlation-id``: a new UUID per call, or the caller's own
(``correlation_id=`` on the namespace methods), the same on all of that call's retries, the resend
after a 401 and the idempotent resends. ``list_all`` sends one request per page: with
``correlation_id=`` every page request carries that id (so one id finds the whole listing); without
it each page gets its own new id. The services log it on every line for that request, next to
the gateway's request id (``x-amzn-requestid``), and errors carry both (``correlation_id``,
``request_id``), so support can find the call from either.
"""

import contextlib
import contextvars
import uuid
from typing import Any, Dict, Iterator, Mapping, Optional, Tuple

HEADER = "x-correlation-id"

_CALLER: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "astrada_correlation_id", default=None)


@contextlib.contextmanager
def use(correlation_id: Optional[str]) -> Iterator[None]:
    """Calls made inside the block send ``correlation_id`` (None: a new UUID per call)."""
    token = _CALLER.set(correlation_id or None)
    try:
        yield
    finally:
        _CALLER.reset(token)


def with_id(headers: Optional[Mapping[str, Any]]) -> Tuple[Dict[str, Any], str]:
    """The headers with an x-correlation-id (one already there, the caller's, or a new UUID)."""
    out = dict(headers or {})
    for key, value in out.items():
        if key.lower() == HEADER and value:
            return out, str(value)
    correlation_id = _CALLER.get() or str(uuid.uuid4())
    out[HEADER] = correlation_id
    return out, correlation_id
