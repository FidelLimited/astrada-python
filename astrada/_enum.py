# coding: utf-8
"""The base of the enums in astrada.enums. Hand-written; not generated.

Each member is a ``str`` holding the API's value, so it goes wherever a string is expected (a
request field, a filter, a dict key) and compares equal to the plain string a response holds:
``transaction_message.message_type == MessageType.AUTH_REQU``. ``str()`` and ``f"{...}"`` give the
value on every Python version (a plain ``(str, Enum)`` gives ``MessageType.AUTH_REQU`` from
``str()``, and from ``f"{...}"`` on 3.12 and later). Not ``enum.StrEnum``: that needs Python 3.11.

``MessageType("NEW")`` raises ValueError for a value this SDK does not know; while a response or a
webhook is parsed (``astrada._lenient.lenient()``) it gives a member that holds the value instead,
as the generated CardSubscriptionDeactivationReason does. Model fields stay plain strings, so a
response with a value newer than this SDK keeps it as the string the API sent.
"""

from enum import Enum
from typing import Any, Optional

from astrada._lenient import active as _lenient_active


class _OpenStrEnum(str, Enum):
    """A ``str`` enum that prints its value and keeps an unknown value while a response is parsed."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return format(str(self.value), format_spec)

    @classmethod
    def _missing_(cls, value: object) -> Optional[Any]:
        """A value added to the API after this release: kept as-is when parsing a response."""
        if _lenient_active() and isinstance(value, str):
            member = str.__new__(cls, value)
            member._name_ = str(value)
            member._value_ = value
            return member
        return None
