# coding: utf-8
"""Amounts in major and minor units. Hand-written; not generated.

Every amount the API returns is in the currency's major unit (``12.34`` USD), while the sandbox
simulations take whole minor units (``1234``). :func:`to_minor_units` and :func:`from_minor_units`
convert between the two with each currency's ISO 4217 minor unit, the same table as the TypeScript
SDK's ``toMinorUnits`` and ``fromMinorUnits``. Add amounts as whole minor units (or as Decimals),
never as floats, and the totals stay exact.
"""

from decimal import MAX_PREC, ROUND_HALF_UP, Context, Decimal
from string import ascii_letters
from typing import Dict, Union

_MINOR_DIGITS: Dict[str, int] = {
    "BIF": 0, "CLP": 0, "DJF": 0, "GNF": 0, "ISK": 0, "JPY": 0, "KMF": 0, "KRW": 0, "PYG": 0,
    "RWF": 0, "UGX": 0, "UYI": 0, "VND": 0, "VUV": 0, "XAF": 0, "XOF": 0, "XPF": 0,
    "BHD": 3, "IQD": 3, "JOD": 3, "KWD": 3, "LYD": 3, "OMR": 3, "TND": 3,
    "CLF": 4, "UYW": 4,
}
"""Currencies whose minor unit is not 1/100 (ISO 4217). Every other currency has 2 decimals."""

_EXACT = Context(prec=MAX_PREC)
# Amounts of 10**31 or more major units are refused: far above any real amount.
_MAX_EXPONENT = 30
"""Enough precision that scaling and rounding an amount never rounds it a second time."""


def _digits(currency: object) -> int:
    if not (isinstance(currency, str) and len(currency) == 3
            and all(c in ascii_letters for c in currency)):
        raise ValueError("currency must be a 3-letter ISO 4217 code (got %r)" % (currency,))
    return _MINOR_DIGITS.get(currency.upper(), 2)


def to_minor_units(amount: Union[int, float, Decimal], currency: str) -> int:
    """An amount in major units (what transactions return: ``12.34`` USD) as a whole number of
    minor units (what the sandbox simulations take: ``1234``). Rounds half away from zero.

    A float is read as the shortest text that gives it back (``0.1`` is 0.1, not the binary value
    just above it), so ``to_minor_units(0.1 + 0.2, "USD")`` is 30.

    ```python
    to_minor_units(45, "USD")     # 4500
    to_minor_units(12.34, "USD")  # 1234
    to_minor_units(1500, "JPY")   # 1500
    ```

    :param amount: an ``int``, ``float`` or ``Decimal`` (not a bool)
    :param currency: a 3-letter ISO 4217 code, in either case (``"USD"``, ``"jpy"``)
    :raises TypeError: ``amount`` is not a number
    :raises ValueError: ``amount`` is NaN or infinite or 10**31 or more, or ``currency`` is
        not 3 letters
    """
    if isinstance(amount, bool) or not isinstance(amount, (int, float, Decimal)):
        raise TypeError("amount must be a number (got %r)" % (amount,))
    exact = Decimal(str(amount)) if isinstance(amount, float) else Decimal(amount)
    if not exact.is_finite():
        raise ValueError("amount must be a finite number (got %r)" % (amount,))
    if not exact.is_zero() and exact.adjusted() > _MAX_EXPONENT:
        # Without a bound, Decimal("1E+100000000") would build a 100-million-digit int.
        raise ValueError("amount is too large to count in minor units (got %r)" % (amount,))
    scaled = exact.scaleb(_digits(currency), context=_EXACT)
    return int(scaled.to_integral_value(rounding=ROUND_HALF_UP, context=_EXACT))


def from_minor_units(minor: int, currency: str) -> Decimal:
    """A whole number of minor units (``4500``) as an amount in major units (``Decimal("45")``
    USD). Exact, with no trailing zeros after the point: ``1234`` USD is ``Decimal("12.34")``,
    ``1230`` is ``Decimal("12.3")``.

    A Decimal, not a float: it holds the amount exactly, adds up exactly, and prints as written.

    :param minor: an ``int`` (not a bool)
    :param currency: a 3-letter ISO 4217 code, in either case
    :raises TypeError: ``minor`` is not an int
    :raises ValueError: ``currency`` is not 3 letters
    """
    if isinstance(minor, bool) or not isinstance(minor, int):
        raise TypeError("minor must be a whole number (got %r)" % (minor,))
    places = _digits(currency)
    # Drop the zeros that would trail the point: 1230 cents is 12.3, 4500 is 45.
    while places and minor % 10 == 0:
        minor //= 10
        places -= 1
    return Decimal(minor).scaleb(-places, context=_EXACT)
