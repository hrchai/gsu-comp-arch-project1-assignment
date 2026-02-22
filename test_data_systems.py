#!/usr/bin/env python3
#
# Amy Chai
# CSC 4210/6210 — Computer Architecture, Spring 2026
# Task 1: Data Systems — Unit Tests

import unittest
from data_systems import (
    parse_decimal_input,
    detect_overflow,
    apply_saturation,
    decimal_to_binary,
    binary_to_decimal,
    binary_to_hex,
    format_output,
    convert,
    MAX_INT32,
    MIN_INT32,
)


class TestParseInput(unittest.TestCase):

    def test_positive(self):
        self.assertEqual(parse_decimal_input("123"), 123)

    def test_negative(self):
        self.assertEqual(parse_decimal_input("-45"), -45)

    def test_zero(self):
        self.assertEqual(parse_decimal_input("0"), 0)

    def test_whitespace(self):
        self.assertEqual(parse_decimal_input("  42  "), 42)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            parse_decimal_input("abc")

    def test_hex_rejected(self):
        with self.assertRaises(ValueError):
            parse_decimal_input("0xFF")


class TestOverflowDetection(unittest.TestCase):

    def test_in_range(self):
        self.assertEqual(detect_overflow(100), 0)
        self.assertEqual(detect_overflow(-100), 0)
        self.assertEqual(detect_overflow(0), 0)

    def test_at_boundary(self):
        self.assertEqual(detect_overflow(MAX_INT32), 0)
        self.assertEqual(detect_overflow(MIN_INT32), 0)

    def test_above_max(self):
        self.assertEqual(detect_overflow(MAX_INT32 + 1), 1)

    def test_below_min(self):
        self.assertEqual(detect_overflow(MIN_INT32 - 1), 1)


class TestSaturation(unittest.TestCase):

    def test_no_clamping(self):
        val, flag = apply_saturation(500)
        self.assertEqual(val, 500)
        self.assertEqual(flag, 0)

    def test_clamp_high(self):
        val, flag = apply_saturation(MAX_INT32 + 1)
        self.assertEqual(val, MAX_INT32)
        self.assertEqual(flag, 1)

    def test_clamp_low(self):
        val, flag = apply_saturation(MIN_INT32 - 1)
        self.assertEqual(val, MIN_INT32)
        self.assertEqual(flag, 1)


class TestDecimalToBinary(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(decimal_to_binary(0), "0" * 32)

    def test_one(self):
        self.assertEqual(decimal_to_binary(1), "0" * 31 + "1")

    def test_negative_one(self):
        # -1 in two's complement is all 1s
        self.assertEqual(decimal_to_binary(-1), "1" * 32)

    def test_positive_123(self):
        expected = "00000000000000000000000001111011"
        self.assertEqual(decimal_to_binary(123), expected)

    def test_negative_123(self):
        expected = "11111111111111111111111110000101"
        self.assertEqual(decimal_to_binary(-123), expected)

    def test_max_int32(self):
        expected = "0" + "1" * 31
        self.assertEqual(decimal_to_binary(MAX_INT32), expected)

    def test_min_int32(self):
        expected = "1" + "0" * 31
        self.assertEqual(decimal_to_binary(MIN_INT32), expected)


class TestBinaryToDecimal(unittest.TestCase):

    def test_roundtrip_positive(self):
        self.assertEqual(binary_to_decimal(decimal_to_binary(123)), 123)

    def test_roundtrip_negative(self):
        self.assertEqual(binary_to_decimal(decimal_to_binary(-123)), -123)

    def test_roundtrip_zero(self):
        self.assertEqual(binary_to_decimal(decimal_to_binary(0)), 0)

    def test_roundtrip_max(self):
        self.assertEqual(binary_to_decimal(decimal_to_binary(MAX_INT32)), MAX_INT32)

    def test_roundtrip_min(self):
        self.assertEqual(binary_to_decimal(decimal_to_binary(MIN_INT32)), MIN_INT32)


class TestBinaryToHex(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(binary_to_hex("0" * 32), "0x00000000")

    def test_max_int32(self):
        self.assertEqual(binary_to_hex("0" + "1" * 31), "0x7FFFFFFF")

    def test_min_int32(self):
        self.assertEqual(binary_to_hex("1" + "0" * 31), "0x80000000")

    def test_negative_12(self):
        binary_str = decimal_to_binary(-12)
        self.assertEqual(binary_to_hex(binary_str), "0xFFFFFFF4")

    def test_all_ones(self):
        self.assertEqual(binary_to_hex("1" * 32), "0xFFFFFFFF")


class TestConvertPipeline(unittest.TestCase):
    """End-to-end tests through the convert() function (FR7/FR8)."""

    def test_positive_bin(self):
        r = convert("123", "BIN")
        self.assertEqual(r["value_out"], "00000000000000000000000001111011")
        self.assertEqual(r["overflow"], 0)
        self.assertEqual(r["saturated"], 0)

    def test_positive_dec(self):
        r = convert("123", "DEC")
        self.assertEqual(r["value_out"], "123")

    def test_positive_hex(self):
        r = convert("123", "HEX")
        self.assertEqual(r["value_out"], "0x0000007B")

    def test_zero_all_formats(self):
        for fmt, expected in [("DEC", "0"), ("BIN", "0" * 32), ("HEX", "0x00000000")]:
            r = convert("0", fmt)
            self.assertEqual(r["value_out"], expected)
            self.assertEqual(r["overflow"], 0)
            self.assertEqual(r["saturated"], 0)

    def test_negative(self):
        r = convert("-123", "DEC")
        self.assertEqual(r["value_out"], "-123")
        self.assertEqual(r["overflow"], 0)
        self.assertEqual(r["saturated"], 0)

    def test_max_boundary(self):
        r = convert(str(MAX_INT32), "DEC")
        self.assertEqual(r["value_out"], str(MAX_INT32))
        self.assertEqual(r["overflow"], 0)
        self.assertEqual(r["saturated"], 0)

    def test_min_boundary(self):
        r = convert(str(MIN_INT32), "DEC")
        self.assertEqual(r["value_out"], str(MIN_INT32))
        self.assertEqual(r["overflow"], 0)
        self.assertEqual(r["saturated"], 0)

    def test_overflow_above_max(self):
        r = convert(str(MAX_INT32 + 1), "DEC")
        self.assertEqual(r["value_out"], str(MAX_INT32))
        self.assertEqual(r["overflow"], 1)
        self.assertEqual(r["saturated"], 1)

    def test_overflow_below_min(self):
        r = convert(str(MIN_INT32 - 1), "DEC")
        self.assertEqual(r["value_out"], str(MIN_INT32))
        self.assertEqual(r["overflow"], 1)
        self.assertEqual(r["saturated"], 1)

    def test_overflow_hex(self):
        r = convert(str(MAX_INT32 + 1), "HEX")
        self.assertEqual(r["value_out"], "0x7FFFFFFF")
        self.assertEqual(r["overflow"], 1)
        self.assertEqual(r["saturated"], 1)


if __name__ == "__main__":
    unittest.main()
