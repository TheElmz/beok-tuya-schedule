"""Reference tests using synthetic schedules only; no device/network access."""

import base64
from copy import deepcopy
import json
from pathlib import Path
import unittest

from beok_codec import decode_day, encode_day, SUPPORTED_PRODUCT_IDS


FIXTURE = json.loads((Path(__file__).parent / "synthetic_week.json").read_text())
PERIODS = FIXTURE["periods"]


class CodecTests(unittest.TestCase):
    def test_synthetic_golden_vectors_for_both_products_and_all_weekdays(self):
        for product in SUPPORTED_PRODUCT_IDS:
            for entry in FIXTURE["days"]:
                with self.subTest(product=product, day=entry["day"]):
                    result = decode_day(entry["day"], entry["raw"], product_id=product)
                    self.assertEqual(result["periods"], PERIODS)
                    self.assertEqual(result["dp_id"], entry["dp_id"])
                    self.assertEqual(encode_day(entry["day"], result["periods"], product_id=product), entry["raw"])

    def test_copy_changes_only_the_weekday_prefix(self):
        source = base64.b64decode(FIXTURE["days"][0]["raw"])
        target = base64.b64decode(encode_day(7, PERIODS))
        self.assertEqual(target[0], 7)
        self.assertEqual(source[1:], target[1:])

    def test_single_edit_preserves_the_other_five_records(self):
        edited = deepcopy(PERIODS)
        edited[2] = {"time": "10:50", "temperature_c": 21.5}
        before = base64.b64decode(encode_day(4, PERIODS))
        after = base64.b64decode(encode_day(4, edited))
        self.assertEqual(before[:9], after[:9])
        self.assertEqual(before[13:], after[13:])
        self.assertEqual(decode_day(4, base64.b64encode(after).decode())["periods"], edited)

    def test_high_temperature_byte_and_decimal_scaling(self):
        sample = deepcopy(PERIODS)
        sample[2]["temperature_c"] = 42.5
        raw = base64.b64decode(encode_day(1, sample))
        self.assertEqual(raw[11:13], bytes([1, 169]))
        self.assertEqual(decode_day(1, base64.b64encode(raw).decode())["periods"][2]["temperature_c"], 42.5)

    def test_wrong_profile_or_weekday_is_rejected(self):
        for day in (True, 1.0, 0, 8, "1"):
            with self.subTest(day=day), self.assertRaises(ValueError):
                encode_day(day, PERIODS)
        with self.assertRaises(ValueError):
            encode_day(1, PERIODS, product_id="unverified_model")
        with self.assertRaises(ValueError):
            decode_day(2, FIXTURE["days"][0]["raw"])

    def test_bad_base64_length_and_time_are_rejected(self):
        for value in (None, "not-base64!", base64.b64encode(bytes(24)).decode()):
            with self.subTest(value=value), self.assertRaises(ValueError):
                decode_day(1, value)
        raw = bytearray(base64.b64decode(FIXTURE["days"][0]["raw"]))
        raw[1] = 24
        with self.assertRaises(ValueError):
            decode_day(1, base64.b64encode(raw).decode())

    def test_duplicate_unordered_and_malformed_periods_are_rejected(self):
        for clock in ("05:15", "04:00", "24:00", "12:60", "8:00"):
            sample = deepcopy(PERIODS)
            sample[1]["time"] = clock
            with self.subTest(clock=clock), self.assertRaises(ValueError):
                encode_day(1, sample)
        with self.assertRaises(ValueError):
            encode_day(1, PERIODS[:-1])

    def test_temperatures_are_never_silently_rounded(self):
        for value in (True, "20.5", float("nan"), float("inf"), -1, 6553.6, 20.25):
            sample = deepcopy(PERIODS)
            sample[0]["temperature_c"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                encode_day(1, sample)


if __name__ == "__main__":
    unittest.main()
