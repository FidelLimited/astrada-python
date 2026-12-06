"""to_minor_units and from_minor_units (astrada/money.py): the TypeScript SDK's toMinorUnits and
fromMinorUnits, with the same currency table, exact, and refusing what TypeScript refuses."""

import math
from decimal import Decimal

import pytest

import astrada
from astrada.money import _MINOR_DIGITS


@pytest.mark.parametrize("amount, currency, minor", [
    (45, "USD", 4500),
    (12.34, "USD", 1234),
    (0.1 + 0.2, "USD", 30),  # 0.30000000000000004 reads as written: no float noise
    (1.005, "USD", 101),  # half away from zero, from the float's text (1.005), not its binary value
    (2.675, "usd", 268),
    (-5.5, "USD", -550),
    (-0.005, "USD", -1),  # half away from zero on the negative side too
    (-0.004, "USD", 0),
    (-0.0, "USD", 0),
    (1500, "JPY", 1500),
    (1500.5, "JPY", 1501),
    (1.2345, "KWD", 1235),
    (1.23456, "CLF", 12346),
    (Decimal("19.99"), "EUR", 1999),
    (Decimal("0.125"), "GBP", 13),
    (10 ** 30, "USD", 10 ** 32),  # past a float's exact range: still exact
    (Decimal("12345678901234567890123456789.01"), "USD", 1234567890123456789012345678901),
])
def test_to_minor_units(amount, currency, minor):
    assert astrada.to_minor_units(amount, currency) == minor
    assert type(astrada.to_minor_units(amount, currency)) is int


@pytest.mark.parametrize("minor, currency, amount, text", [
    (4500, "USD", Decimal(45), "45"),
    (1234, "USD", Decimal("12.34"), "12.34"),
    (1230, "USD", Decimal("12.3"), "12.3"),
    (5, "USD", Decimal("0.05"), "0.05"),
    (-550, "USD", Decimal("-5.5"), "-5.5"),
    (0, "USD", Decimal(0), "0"),
    (1500, "JPY", Decimal(1500), "1500"),
    (1235, "kwd", Decimal("1.235"), "1.235"),
    (12346, "CLF", Decimal("1.2346"), "1.2346"),
    (10 ** 40 + 1, "USD", Decimal("1" + "0" * 38 + ".01"), "1" + "0" * 38 + ".01"),
])
def test_from_minor_units(minor, currency, amount, text):
    assert astrada.from_minor_units(minor, currency) == amount
    assert str(astrada.from_minor_units(minor, currency)) == text


def test_the_two_round_trip():
    for currency in ("USD", "JPY", "KWD", "CLF"):
        for minor in (-123456, -1, 0, 1, 99, 100, 123456):
            assert astrada.to_minor_units(astrada.from_minor_units(minor, currency), currency) == minor


def test_the_currency_table_is_the_typescript_sdks():
    assert {code: digits for code, digits in _MINOR_DIGITS.items() if digits == 0} == dict.fromkeys(
        "BIF CLP DJF GNF ISK JPY KMF KRW PYG RWF UGX UYI VND VUV XAF XOF XPF".split(), 0)
    assert {code for code, digits in _MINOR_DIGITS.items() if digits == 3} == set(
        "BHD IQD JOD KWD LYD OMR TND".split())
    assert {code for code, digits in _MINOR_DIGITS.items() if digits == 4} == {"CLF", "UYW"}
    assert astrada.to_minor_units(1, "XYZ") == 100  # any other code has 2 decimals


@pytest.mark.parametrize("amount", [math.nan, math.inf, -math.inf, Decimal("NaN"), Decimal("sNaN"),
                                    Decimal("Infinity")])
def test_a_non_finite_amount_is_refused(amount):
    with pytest.raises(ValueError, match="finite"):
        astrada.to_minor_units(amount, "USD")


@pytest.mark.parametrize("amount", ["12.34", None, True, [1]])
def test_an_amount_that_is_not_a_number_is_refused(amount):
    with pytest.raises(TypeError):
        astrada.to_minor_units(amount, "USD")


@pytest.mark.parametrize("minor", [12.5, 4500.0, Decimal(4500), "4500", True, None])
def test_minor_units_must_be_an_int(minor):
    with pytest.raises(TypeError):
        astrada.from_minor_units(minor, "USD")


@pytest.mark.parametrize("currency", ["US", "USDT", "US1", "U$D", "", " USD", "USD\n", "ÜSD",
                                      "ＵSD", None, 840])
def test_a_currency_that_is_not_three_letters_is_refused(currency):
    with pytest.raises(ValueError, match="3-letter"):
        astrada.to_minor_units(1, currency)
    with pytest.raises(ValueError, match="3-letter"):
        astrada.from_minor_units(1, currency)


def test_refuses_amounts_too_large_to_count() -> None:
    import pytest
    from decimal import Decimal
    from astrada import to_minor_units
    with pytest.raises(ValueError):
        to_minor_units(Decimal("1E+100000000"), "USD")
    with pytest.raises(ValueError):
        to_minor_units(Decimal("1E+31"), "USD")
    assert to_minor_units(Decimal("9E+29"), "USD") == 9 * 10**31
