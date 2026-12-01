# coding: utf-8
"""oneOf fields whose choices are plain values. Hand-written; not generated.

A oneOf of plain values (a country list or ``"*"``; a number or a string) is read as the value
itself, as in the TypeScript and Java SDKs: ``subaccount.countries`` is ``["USA", "CAN"]`` or
``"*"``, not a wrapper object. scripts/value_one_of.py turns each such generated wrapper class into
a typed alias (``VisaCountriesOrWildcard = Union[List[str], str]``) that still runs the
definition's checks on a value you send. A oneOf of objects keeps its class.
"""

from typing import Any


def read_value(kind: Any, value: Any) -> Any:
    """A field's value read from JSON: a model through its ``from_dict``, a plain value as it is
    (its alias validates it when the model is built)."""
    from_dict = getattr(kind, "from_dict", None)
    return from_dict(value) if callable(from_dict) else value


def write_value(value: Any) -> Any:
    """A field's value written to JSON: a model through its ``to_dict``, a plain value as it is."""
    to_dict = getattr(value, "to_dict", None)
    return to_dict() if callable(to_dict) else value
