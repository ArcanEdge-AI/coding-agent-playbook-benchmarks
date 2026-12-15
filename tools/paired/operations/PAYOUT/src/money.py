import re
from decimal import Decimal


def int64(value):
    if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
        raise ValueError("expected signed 64-bit integer cents")
    return value


def cents(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value
    ):
        raise ValueError("invalid USD decimal")

    # Work directly with the coefficient to avoid decimal context rounding.
    amount = Decimal(value)
    if amount.is_zero():
        return 0
    sign, digits, exponent = amount.as_tuple()
    width = len(digits) + exponent + 2
    if not 1 <= width <= 19 or any(digits[width:]):
        raise ValueError("out of range or fractional cents")
    magnitude = int("".join(map(str, digits[:width])).ljust(width, "0"))
    return int64(-magnitude if sign else magnitude)
