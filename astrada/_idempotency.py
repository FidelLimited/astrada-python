# coding: utf-8
"""Idempotency keys on creates, and capturing a response's headers. Hand-written; not generated.

A create whose operation declares an ``Idempotency-Key`` header (listed from the API definitions
in ``astrada/_idempotent_routes.py`` when the SDK is built) is sent with a key: the one you pass
(``_headers={"Idempotency-Key": ...}`` or ``idempotency_key=`` on the resource methods), else a new
UUID. Only those creates are retried, always under the same key, with the normal retry rules
(408, 429, 5xx and connection errors), plus a 409 ``IDEMPOTENCY_KEY_IN_FLIGHT`` (the first request
with that key is still running). A 422 ``IDEMPOTENCY_KEY_REUSED`` (same key, other body) is never
retried and raises :class:`astrada.IdempotencyKeyReusedError`. A create whose operation does not
declare the header is never sent twice.

Which creates take an ``Idempotency-Key``, and how to retry them yourself: see the
[README](https://fidellimited.github.io/astrada-python/astrada.html#idempotency-keys).
"""

import contextlib
import contextvars
import json
import re
import time
import uuid
from typing import Any, Callable, Dict, Iterator, Mapping, Optional, Union
from urllib.parse import unquote, urlsplit

from urllib3.util.retry import Retry

from astrada import _idempotent_routes
from astrada._retry import DEFAULT_MAX_RETRIES, MAX_RETRY_AFTER, build_retry, with_jitter

HEADER = "Idempotency-Key"
REPLAYED_HEADER = "Idempotent-Replayed"
IN_FLIGHT_CODE = "IDEMPOTENCY_KEY_IN_FLIGHT"
KEY_PATTERN = re.compile(r"[\x21-\x7E]{1,255}")
r"""The API's rule for an ``Idempotency-Key``: 1 to 255 printable ASCII characters, no spaces (the
definition's ``minLength``, ``maxLength`` and ``pattern: ^[\x21-\x7E]+$``). Any other key answers
``400 IDEMPOTENCY_KEY_INVALID``, so ``idempotency_key=`` on the resource methods is checked before
sending."""


def valid_key(key: object) -> bool:
    """True when ``key`` is a string the API accepts as an ``Idempotency-Key``."""
    return isinstance(key, str) and KEY_PATTERN.fullmatch(key) is not None


def declared(method: str, url: str, host: Optional[str], package: str = "astrada") -> bool:
    """True when the operation at ``method url`` of the API that ``package``'s client sends
    (``astrada``, ``astrada.banking``) declares an Idempotency-Key header. The routes are kept per
    API, so the same path on the other API is not matched."""
    path = urlsplit(url).path
    base = urlsplit(host or "").path.rstrip("/")
    if base and path.startswith(base):
        path = path[len(base):]
    path = unquote(path).lower() or "/"
    verb = method.upper()
    routes = _idempotent_routes.IDEMPOTENT_ROUTES.get(package, [])
    return any(m == verb and p.match(path) for m, p in routes)


def with_key(headers: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """The headers with an Idempotency-Key: the caller's, or a new UUID."""
    out = dict(headers or {})
    if not any(k.lower() == HEADER.lower() and v for k, v in out.items()):
        out[HEADER] = str(uuid.uuid4())
    return out


def retry_for_create(retries: Union[None, int, Retry]) -> Retry:
    """The client's retry rules, with POST allowed: safe because the key makes a repeat a replay."""
    retry = build_retry(retries)
    allowed = retry.allowed_methods
    if allowed:
        retry = retry.new(allowed_methods=frozenset(allowed) | {"POST"})
    return retry


def max_retries(retries: Union[None, int, Retry]) -> int:
    """How many times a 409 IDEMPOTENCY_KEY_IN_FLIGHT is retried: the retry count the client was
    given (a count, or a Retry's ``total``, else its ``status``), else the default."""
    if retries is None or (isinstance(retries, int) and not isinstance(retries, bool)):
        return DEFAULT_MAX_RETRIES if retries is None else max(0, int(retries))
    if isinstance(retries, Retry):
        for count in (retries.total, retries.status):
            if isinstance(count, int) and not isinstance(count, bool):
                return max(0, count)
    return DEFAULT_MAX_RETRIES


def in_flight(response: Any) -> bool:
    """A 409 whose code says the first request with this key is still running."""
    if getattr(response, "status", None) != 409:
        return False
    response.read()
    try:
        body = json.loads((response.data or b"").decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return False
    return isinstance(body, dict) and IN_FLIGHT_CODE in (body.get("code"), body.get("errorCode"))


def wait_seconds(response: Any, attempt: int) -> Optional[float]:
    """The wait before resending, on the rule of astrada._retry: Retry-After plus up to 25% at
    random (with_jitter, so parallel creates spread out) when the API gives one, but None (stop
    retrying) when it asks for more than MAX_RETRY_AFTER (checked before the jitter); else 0.5 s
    doubling, at most 8 s (0.5 s, then 1 s with the default two retries; urllib3's own waits
    differ: none, 1 s, 2 s). A malformed Retry-After means the usual backoff."""
    value = response.getheader("Retry-After") if hasattr(response, "getheader") else None
    if value is not None:
        try:
            wait = max(0.0, float(value))
        except ValueError:
            wait = None
        if wait is not None:
            return None if wait > MAX_RETRY_AFTER else with_jitter(wait)
    return min(8.0, 0.5 * (2 ** attempt))


_sleep: Callable[[float], None] = time.sleep


def send_create(send: Callable[[], Any], retries: Union[None, int, Retry]) -> Any:
    """Send a declared create, again after each 409 in-flight answer, while retries remain. Each
    send carries urllib3's own retries (a 408, 429 or 5xx), so a create is sent at most
    (1 + retries) * (1 + retries) times, all under one key."""
    response = send()
    for attempt in range(max_retries(retries)):
        if not in_flight(response):
            break
        wait = wait_seconds(response, attempt)
        if wait is None:
            break  # the API asked for a longer wait than the SDK waits: raise it now
        _sleep(wait)
        response = send()
    return response


class CapturedResponse:
    """The status and headers of the last answer received inside :func:`capture_response`."""

    def __init__(self) -> None:
        self.status: Optional[int] = None
        self.headers: Dict[str, str] = {}
        self.correlation_id: Optional[str] = None
        """The x-correlation-id the call was sent with."""

    def header(self, name: str) -> Optional[str]:
        for key, value in self.headers.items():
            if key.lower() == name.lower():
                return value
        return None

    @property
    def idempotent_replayed(self) -> bool:
        """True when the API answered a create from its idempotency record (the
        ``Idempotent-Replayed: true`` header): the object was made by an earlier call with the same
        key, not by this one.

        Which creates take an ``Idempotency-Key``, and how to retry them yourself: see the
        [README](https://fidellimited.github.io/astrada-python/astrada.html#idempotency-keys).
        """
        return (self.header(REPLAYED_HEADER) or "").strip().lower() == "true"

    @property
    def request_id(self) -> Optional[str]:
        """The request id the API answered with, if any (quote it to Astrada support)."""
        return self.header("x-amzn-requestid") or self.header("x-request-id")


_CAPTURE: contextvars.ContextVar[Optional[CapturedResponse]] = contextvars.ContextVar(
    "astrada_capture_response", default=None)


@contextlib.contextmanager
def capture_response() -> Iterator[CapturedResponse]:
    """Read the status and headers of the API's answer to the calls made inside the block::

        with astrada.capture_response() as response:
            webhook = client.webhooks.create({...})
        print(response.status, response.request_id)

    It holds the last answer received in the block (per thread and per async task).
    ``response.idempotent_replayed`` is for idempotency keys.

    Which creates take an ``Idempotency-Key``, and how to retry them yourself: see the
    [README](https://fidellimited.github.io/astrada-python/astrada.html#idempotency-keys).
    """
    captured = CapturedResponse()
    token = _CAPTURE.set(captured)
    try:
        yield captured
    finally:
        _CAPTURE.reset(token)


def record(response: Any) -> None:
    """Called for every answer; keeps it when a capture_response block is open."""
    captured = _CAPTURE.get()
    if captured is None:
        return
    captured.status = getattr(response, "status", None)
    captured.correlation_id = getattr(response, "correlation_id", None)
    headers = response.getheaders() if hasattr(response, "getheaders") else {}
    captured.headers = {str(k): str(v) for k, v in dict(headers or {}).items()}
