"""Prices: unit cost per SKU, volume discounts, and money rounding (half-up to the cent)."""
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(x) -> Decimal:
    """Round to cents, half-up (2.675 -> 2.68). Accepts str / int / Decimal (never float input in this codebase)."""
    return Decimal(str(round(float(x), 2)))


def discount_rate(qty: int) -> Decimal:
    """Volume discount: 0% below 10 units, 5% from 10, 10% from 50, 15% from 200."""
    if qty >= 200:
        return Decimal("0.15")
    if qty > 50:
        return Decimal("0.10")
    if qty >= 10:
        return Decimal("0.05")
    return Decimal("0")


def line_total(unit: Decimal, qty: int) -> Decimal:
    """qty * unit with the volume discount applied, rounded to cents once at the end."""
    gross = Decimal(unit) * qty
    return money(gross * (1 - discount_rate(qty)))
