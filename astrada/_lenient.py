# coding: utf-8
"""Response parsing that tolerates values the SDK does not know yet. Hand-written; not generated.

Enum checks in the generated models stop a request with a value the API does not accept. When the
SDK parses a response (or a webhook) instead, a value added to the API after this SDK was released
must not fail the call: inside :func:`lenient` the enum checks keep the unknown value as a plain
string.

Inside :func:`lenient`, a required field the body leaves out is read as None (the same rule as the
TypeScript and Java SDKs), unless the read is strict (``Astrada(strict=True)``,
``WebhookHandler(secret, strict=True)``): then it fails with an error naming the field's path.
"""

import contextlib
import contextvars
from typing import Any, Dict, Iterator, List, Optional, Tuple, Type

from pydantic import ValidationError, create_model

_LENIENT: contextvars.ContextVar[bool] = contextvars.ContextVar("astrada_lenient", default=False)
_STRICT: contextvars.ContextVar[bool] = contextvars.ContextVar("astrada_strict", default=False)
_MATCHING: contextvars.ContextVar[bool] = contextvars.ContextVar("astrada_matching", default=False)


@contextlib.contextmanager
def matching_variants() -> Iterator[None]:
    """While a oneOf picks its variant: a missing required field fails the variant, as sent."""
    token = _MATCHING.set(True)
    try:
        yield
    finally:
        _MATCHING.reset(token)


def active() -> bool:
    """True while a response or webhook is being parsed."""
    return _LENIENT.get()


@contextlib.contextmanager
def lenient(strict: bool = False) -> Iterator[None]:
    token = _LENIENT.set(True)
    strict_token = _STRICT.set(strict)
    try:
        yield
    finally:
        _STRICT.reset(strict_token)
        _LENIENT.reset(token)


def strict_active() -> bool:
    """True while a response or webhook is read strictly."""
    return _LENIENT.get() and _STRICT.get()


def check_required(cls: Type[Any], obj: Dict[str, Any], required: Tuple[str, ...]) -> None:
    """In a strict read of a response, a required key the body leaves out (nullable or not) fails,
    named. Elsewhere ``from_dict`` behaves as in 2.x (a missing nullable required field is None);
    request bodies are checked by the 3.0 methods themselves (astrada.resources)."""
    if not strict_active():
        return
    missing = [key for key in required if key not in obj]
    if missing:
        raise ValidationError.from_exception_data(
            cls.__name__, [{"type": "missing", "loc": (key,), "input": obj} for key in missing])


_RELAXED: Dict[Tuple[type, Tuple[str, ...]], Type[Any]] = {}


def _relaxed(cls: Type[Any], names: Tuple[str, ...]) -> Type[Any]:
    """``cls`` with the fields ``names`` optional (default None)."""
    key = (cls, names)
    if key not in _RELAXED:
        fields: Dict[str, Any] = {}
        for name in names:
            field = cls.model_fields[name]
            fields[name] = (Optional[field.annotation], None)
        _RELAXED[key] = create_model(cls.__name__, __base__=cls, **fields)
    return _RELAXED[key]


def _empty_date_time(problem: Any) -> bool:
    """A date or date-time field sent as "" (the Mastercard clearing mapper can send that when it has
    no date): read as None, except in a strict read of a required one."""
    return problem.get("input") == "" and str(problem.get("type", "")).startswith(("datetime", "date"))


def read_missing_as_none(cls: Type[Any], obj: Dict[str, Any], data: Dict[str, Any],
                         error: ValidationError) -> Any:
    """The model, with each required field the body left out read as None, and each date or
    date-time sent as "" read as None; or ``error`` raised again outside a response, or when
    something else failed too. A strict read fails on a missing field and on a required date or
    date-time sent as "" (an optional one sent as "" reads as None)."""
    if not _LENIENT.get() or _MATCHING.get():
        raise error
    strict = _STRICT.get()
    names = []
    by_alias = {(f.alias or n): n for n, f in cls.model_fields.items()}
    empties: List[str] = []
    for problem in error.errors():
        loc = problem.get("loc") or ()
        name = by_alias.get(loc[0]) if loc and isinstance(loc[0], str) else None
        if name is not None and len(loc) == 1 and _empty_date_time(problem):
            if strict and cls.model_fields[name].is_required():
                raise error  # strict reports data that deviates: a required date-time sent as ""
            names.append(name)
            empties.append(str(loc[0]))
            continue
        if strict or name is None or loc[0] in obj:
            raise error  # a field the body has is wrong, or a strict read: not read as None
        names.append(name)
    relaxed = _relaxed(cls, tuple(sorted(set(names))))
    validated = relaxed.model_validate(dict(data, **{key: None for key in empties}))
    return cls.model_construct(_fields_set=validated.model_fields_set,
                               **{n: getattr(validated, n) for n in cls.model_fields})
