"""Centralized rounding utilities aligned with Receita Federal's official standard.

Uses ROUND_HALF_EVEN (ABNT NBR 5891), matching Receita Federal's
ArredondamentoUtils.java in calculadora-rtc-simples-nacional.
"""

from decimal import Decimal, ROUND_HALF_EVEN
from typing import Optional

RFB_ROUNDING_MODE = ROUND_HALF_EVEN
MONEY_QUANT = Decimal("0.01")
RATE_4DP_QUANT = Decimal("0.0001")


def _to_decimal(value: object) -> Decimal:
    """Convert numeric or string input to Decimal without binary float drift."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def round_money(value: Optional[object]) -> Decimal:
    """Round a monetary or 2dp fiscal figure using RFB's ROUND_HALF_EVEN."""
    if value is None:
        return Decimal("0.00")
    return _to_decimal(value).quantize(MONEY_QUANT, rounding=RFB_ROUNDING_MODE)


def round_decimal(value: Optional[object], decimals: int = 2) -> Decimal:
    """Round a value to `decimals` decimal places using RFB's ROUND_HALF_EVEN."""
    quant = Decimal("1").scaleb(-decimals)
    if value is None:
        return Decimal("0").quantize(quant)
    return _to_decimal(value).quantize(quant, rounding=RFB_ROUNDING_MODE)


def to_cents_int(value: Optional[object]) -> int:
    """Convert a monetary amount into integer cents using RFB's ROUND_HALF_EVEN."""
    if value is None or value == "":
        return 0
    if isinstance(value, str) and not value.strip():
        return 0
    return int((round_money(value) * Decimal("100")).to_integral_exact())
