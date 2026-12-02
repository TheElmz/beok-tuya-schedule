"""Transport-independent reference codec for two verified BEOK Tuya products.

This proposal sends no commands and contains no Home Assistant integration.
Encoding validates the byte format, not a thermostat's allowed setpoints.
An eventual controller must apply the model's limits and confirm device reports.
"""

import base64
import binascii
from decimal import Decimal, InvalidOperation
import re


DEFAULT_PRODUCT_ID = "if6pqia2gbtvqa6l"
SUPPORTED_PRODUCT_IDS = frozenset((DEFAULT_PRODUCT_ID, "wb5zvenpm04lf9xd"))
DAY_DP_IDS = {1: 104, 2: 107, 3: 108, 4: 110, 5: 111, 6: 112, 7: 113}


def _validate_profile(day, product_id):
    if product_id not in SUPPORTED_PRODUCT_IDS:
        raise ValueError("Unverified product ID")
    if isinstance(day, bool) or not isinstance(day, int) or day not in DAY_DP_IDS:
        raise ValueError("Weekday must be an integer from 1 to 7, Monday first")


def decode_day(day, value, *, product_id=DEFAULT_PRODUCT_ID):
    """Decode one base64 RAW value into six ordered time/temperature records."""
    _validate_profile(day, product_id)
    if not isinstance(value, str):
        raise ValueError("Expected a base64 string")
    try:
        raw = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as err:
        raise ValueError("Invalid base64") from err
    if len(raw) != 25:
        raise ValueError("Expected exactly 25 decoded bytes")
    if raw[0] != day:
        raise ValueError("Weekday prefix does not match the property")
    periods = []
    previous_minutes = -1
    for offset in range(1, 25, 4):
        hour, minute, high, low = raw[offset:offset + 4]
        if hour > 23 or minute > 59:
            raise ValueError("Invalid time")
        minutes = hour * 60 + minute
        if minutes <= previous_minutes:
            raise ValueError("Start times must be strictly increasing")
        previous_minutes = minutes
        periods.append({
            "time": f"{hour:02d}:{minute:02d}",
            "temperature_c": ((high << 8) | low) / 10,
        })
    return {
        "day": day,
        "code": f"week_program_13_{day}",
        "dp_id": DAY_DP_IDS[day],
        "periods": periods,
    }


def encode_day(day, periods, *, product_id=DEFAULT_PRODUCT_ID):
    """Encode a day; a destination copy must use that destination's prefix.

    Only exact unsigned 16-bit tenths are accepted. This deliberately does not
    infer safe temperature bounds or device step from the RAW property schema.
    """
    _validate_profile(day, product_id)
    if not isinstance(periods, list) or len(periods) != 6:
        raise ValueError("Expected exactly six periods")
    raw = bytearray([day])
    previous_minutes = -1
    for period in periods:
        if not isinstance(period, dict) or set(period) != {"time", "temperature_c"}:
            raise ValueError("Each period must contain time and temperature_c")
        clock = period["time"]
        if not isinstance(clock, str) or re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", clock) is None:
            raise ValueError("Expected an HH:MM start time")
        hour, minute = map(int, clock.split(":"))
        minutes = hour * 60 + minute
        if minutes <= previous_minutes:
            raise ValueError("Start times must be strictly increasing")
        previous_minutes = minutes
        value = period["temperature_c"]
        if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
            raise ValueError("Temperature must be a number")
        try:
            scaled = Decimal(str(value)) * 10
            valid = scaled.is_finite() and 0 <= scaled <= 65535 and scaled == scaled.to_integral_value()
        except InvalidOperation:
            valid = False
        if not valid:
            raise ValueError("Temperature cannot be represented as unsigned 16-bit tenths")
        temperature = int(scaled)
        raw.extend((hour, minute, temperature >> 8, temperature & 255))
    return base64.b64encode(raw).decode("ascii")
