#!/usr/bin/env python3
#
# Amy Chai
# CSC 4210/6210 — Computer Architecture, Spring 2026
# Task 1: Data Systems
#
# 32-bit signed integer conversion module.
# Handles decimal <-> binary (two's complement) <-> hex,
# with overflow detection and saturation.

import sys

WORD_SIZE = 32
MAX_INT32 = (1 << (WORD_SIZE - 1)) - 1    #  2,147,483,647
MIN_INT32 = -(1 << (WORD_SIZE - 1))       # -2,147,483,648


def parse_decimal_input(raw_input):
    """Parse a string as a base-10 signed integer."""
    raw_input = raw_input.strip()
    try:
        return int(raw_input, 10)
    except ValueError:
        raise ValueError(f"Invalid decimal input: '{raw_input}'")


def detect_overflow(value):
    """Return 1 if value is outside the signed 32-bit range, else 0."""
    if value > MAX_INT32 or value < MIN_INT32:
        return 1
    return 0


def apply_saturation(value):
    """
    Clamp value to [MIN_INT32, MAX_INT32].
    Returns (clamped_value, saturated_flag).
    """
    if value > MAX_INT32:
        return MAX_INT32, 1
    if value < MIN_INT32:
        return MIN_INT32, 1
    return value, 0


def decimal_to_binary(value):
    """
    Convert a signed integer (already in 32-bit range) to a 32-bit
    two's complement binary string.

    For non-negative values the representation is just the base-2 expansion.
    For negative values we compute 2^N + x, which gives the two's complement
    bit pattern directly.
    """
    if value >= 0:
        bits = value
    else:
        bits = (1 << WORD_SIZE) + value

    # build string from LSB to MSB, then reverse
    binary_str = ""
    for i in range(WORD_SIZE):
        binary_str = str((bits >> i) & 1) + binary_str

    return binary_str


def binary_to_decimal(binary_str):
    """
    Interpret a 32-bit two's complement string as a signed integer.
    The MSB carries weight -2^31; all other bits carry positive weights.
    """
    if len(binary_str) != WORD_SIZE:
        raise ValueError(f"Expected {WORD_SIZE}-bit string, got {len(binary_str)}")

    sign_bit = int(binary_str[0])
    result = -sign_bit * (1 << (WORD_SIZE - 1))

    for i in range(1, WORD_SIZE):
        result += int(binary_str[i]) * (1 << (WORD_SIZE - 1 - i))

    return result


# nibble -> hex lookup
_NIBBLE_TO_HEX = {
    "0000": "0", "0001": "1", "0010": "2", "0011": "3",
    "0100": "4", "0101": "5", "0110": "6", "0111": "7",
    "1000": "8", "1001": "9", "1010": "A", "1011": "B",
    "1100": "C", "1101": "D", "1110": "E", "1111": "F",
}


def binary_to_hex(binary_str):
    """Convert 32-bit binary string to 0x-prefixed 8-digit hex string."""
    if len(binary_str) != WORD_SIZE:
        raise ValueError(f"Expected {WORD_SIZE}-bit string, got {len(binary_str)}")

    hex_digits = ""
    for start in range(0, WORD_SIZE, 4):
        nibble = binary_str[start:start + 4]
        hex_digits += _NIBBLE_TO_HEX[nibble]

    return "0x" + hex_digits


VALID_FORMATS = {"DEC", "BIN", "HEX"}


def format_output(binary_str, fmt):
    """Format the internal 32-bit binary value as DEC, BIN, or HEX."""
    fmt = fmt.strip().upper()
    if fmt not in VALID_FORMATS:
        raise ValueError(f"Unknown format '{fmt}'. Choose from: {VALID_FORMATS}")

    if fmt == "BIN":
        return binary_str
    elif fmt == "HEX":
        return binary_to_hex(binary_str)
    else:
        return str(binary_to_decimal(binary_str))


def convert(decimal_str, output_format="BIN"):
    """
    Full conversion pipeline.
    Parses decimal input -> checks overflow -> saturates if needed ->
    converts to two's complement -> formats output.

    Returns dict with value_out, overflow (0/1), saturated (0/1).
    """
    value = parse_decimal_input(decimal_str)

    overflow_flag = detect_overflow(value)
    clamped_value, saturated_flag = apply_saturation(value)

    binary_str = decimal_to_binary(clamped_value)
    value_out = format_output(binary_str, output_format)

    return {
        "value_out":  value_out,
        "overflow":   overflow_flag,
        "saturated":  saturated_flag,
    }


# --- CLI for quick manual testing ---
def main():
    if len(sys.argv) != 3:
        print("Usage: python data_systems.py <decimal_value> <DEC|BIN|HEX>")
        sys.exit(1)

    decimal_str = sys.argv[1]
    output_format = sys.argv[2]

    result = convert(decimal_str, output_format)

    print(f"Input (decimal):  {decimal_str}")
    print(f"Output ({output_format:>3s}):     {result['value_out']}")
    print(f"Overflow flag:    {result['overflow']}")
    print(f"Saturated flag:   {result['saturated']}")


if __name__ == "__main__":
    main()
