"""Check YAML text decoding without a filesystem or third-party parser."""

import unittest

from schema_validation import ValidationError
from yaml_authoring import decode_yaml_source


class DecodeYamlSourceTests(unittest.TestCase):
    def test_text_round_trip(self):
        for text in ('name: "桜"\n', 'a: 1\nb: 2\n', 'key: "---"\n', '---suffix\n', '...\u00a0text\n'):
            with self.subTest(text=text):
                self.assertEqual(decode_yaml_source(text.encode(), "memory.yaml"), text)

    def test_rejects_invalid_text_at_supplied_path(self):
        for data in (b"", b"\xff\n", b"\xef\xbb\xbfkey: x\n", b"key: x", b"key: x\r\n",
                     b"k:\tx\n", b"x:\x00\n", b"x:\x1f\n", b"x: y\n\n", b"x: y\n  \n"):
            with self.subTest(data=data):
                self.assert_rejected(data)

    def test_document_markers_at_line_boundaries(self):
        for boundary in ("", "\n", "\u2028", "\u2029"):
            for marker in ("---", "...", "--- x", "%YAML 1.2", "...\u2028x"):
                with self.subTest(boundary=boundary, marker=marker):
                    prefix = "key: x" + boundary if boundary else ""
                    self.assert_rejected((prefix + marker + "\n").encode())

    def assert_rejected(self, data):
        path = "入力/record.yaml"
        with self.assertRaises(ValidationError) as caught:
            decode_yaml_source(data, path)
        self.assertEqual(caught.exception.code, "PACKAGE_AUTHORING_PROFILE_INVALID")
        self.assertEqual(caught.exception.path, path)

    def test_argument_types(self):
        for source, path in (("x\n", "x"), (bytearray(b"x\n"), "x"), (b"x\n", None)):
            with self.subTest(source=source, path=path), self.assertRaises(TypeError):
                decode_yaml_source(source, path)


if __name__ == "__main__":
    unittest.main()
