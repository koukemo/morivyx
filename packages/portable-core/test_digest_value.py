import hashlib
import unittest

import canonical
import decision_markdown


def hash_of(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class DigestValueTests(unittest.TestCase):
    def test_text_prefix_uses_low_utf16_bytes(self):
        self.assertEqual(canonical.digest_value("é𐀀\ud800", None), hash_of(b"\xe9\x00\x00\x00\0null"))
        self.assertEqual(canonical.digest_value("\u0100", True), hash_of(b"\x00\0true"))

    def test_raw_prefix_and_logical_input(self):
        value = {"b": 2, "a": "e\u0301"}
        data = b"\xff\0" + '{"a":"é","b":2}'.encode()
        self.assertEqual(canonical.digest_value(b"\xff", value), hash_of(data))
        self.assertEqual(canonical.digest_value(bytearray(b"\xff"), value, "ignored"), hash_of(data))
        self.assertEqual(canonical.digest_value(memoryview(b"\xff"), value), hash_of(data))
        self.assertEqual(value, {"b": 2, "a": "e\u0301"})

    def test_prefix_is_checked_before_value(self):
        with self.assertRaisesRegex(TypeError, "Received null") as caught:
            canonical.digest_value(None, {"bad": canonical.UNDEFINED})
        self.assertEqual(caught.exception.code, "ERR_INVALID_ARG_TYPE")
        with self.assertRaisesRegex(TypeError, "Received undefined"):
            canonical.digest_value()
        with self.assertRaisesRegex(TypeError, "変換できない値です: undefined"):
            canonical.digest_value("prefix")

    def test_logical_value_failures_preserve_diagnostics(self):
        cyclic = []
        cyclic.append(cyclic)
        for value, message in (
            (-0.0, "安全な整数"), (2**53, "安全な整数"), (float("inf"), "安全な整数"),
            ("\ud800", "単独surrogate"), ({"é": 1, "e\u0301": 2}, "重複する項目です: é"),
            (cyclic, "循環参照"), (b"x", "論理値の対応表"),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(TypeError, message) as caught:
                canonical.digest_value("prefix", value)
            self.assertFalse(hasattr(caught.exception, "code"))

    def test_timestamp_diagnostics_and_existing_contracts(self):
        actual = canonical.digest_value("date", "2026-11-18T12:34:56.1200+01:30")
        self.assertEqual(actual, hash_of(b'date\0"2026-11-18T11:04:56.12Z"'))
        invalid = "2026-02-31T12:00:00+15:00"
        with self.assertRaisesRegex(TypeError, "無効な日時です"):
            canonical.digest_value("date", invalid)
        with self.assertRaisesRegex(ValueError, "invalid time zone"):
            canonical.canonical_json(invalid)
        self.assertEqual(decision_markdown.digest_value("example", None), hash_of(b"example\0null"))
