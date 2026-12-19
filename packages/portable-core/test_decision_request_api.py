import math
import sys
import unittest

from decision_request_api import DecisionRequestError, UNDEFINED, validate_decision_creation_request, validate_decision_revision_request


IDS = ["urn:uuid:11111111-1111-4111-8111-111111111111", "urn:uuid:22222222-2222-4222-8222-222222222222", "urn:uuid:33333333-3333-4333-8333-333333333333"]


def request(operation="creation"):
    return {"format": "morivyx.decision-" + operation + "-request/0.1", "decisionId": IDS[0], "attributes": {"title": "判断"}, "changeSetId": IDS[1], "resultingRevision": "graph:trial", "actor": IDS[2], "recordedAt": "2026-01-01T00:00:00Z"}


class DecisionRequestApiTests(unittest.TestCase):
    def test_success_keeps_request_attributes_and_shared_children(self):
        for operation, validate in [("creation", validate_decision_creation_request), ("revision", validate_decision_revision_request)]:
            value = request(operation)
            child = {"text": "e\u0301"}
            value["attributes"] = {"left": child, "right": child}
            attributes = value["attributes"]
            self.assertIs(validate(value, "requests#part.yaml"), value)
            self.assertIs(value["attributes"], attributes)
            self.assertIs(attributes["left"], attributes["right"])
            self.assertEqual(child["text"], "e\u0301")

    def test_complete_diagnostic_and_pointer_escaping(self):
        value = request()
        value["~a/b"] = True
        with self.assertRaises(DecisionRequestError) as caught:
            validate_decision_creation_request(value, "requests#part.yaml")
        error = caught.exception
        self.assertEqual((error.name, error.code, error.path, error.message), ("PackageError", "DECISION_CREATION_REQUEST_INVALID", "requests#part.yaml#/~0a~1b", "定義されていない項目です: ~a/b"))
        self.assertEqual(str(error), error.message)
        self.assertFalse(hasattr(error, "cause"))

    def test_native_python_insertion_order_does_not_change_reference_first_rejection(self):
        value = request()
        value["2"], value["1"] = True, True
        value["format"] = "wrong"
        before = list(value)
        with self.assertRaises(DecisionRequestError) as caught:
            validate_decision_creation_request(value, "order.yaml")
        self.assertEqual(caught.exception.path, "order.yaml#/1")
        self.assertEqual(list(value), before)

    def test_omitted_null_array_and_empty_map_are_distinguished(self):
        for validate, code in [(validate_decision_creation_request, "CREATION"), (validate_decision_revision_request, "REVISION")]:
            for value in [UNDEFINED, None, [], False, 0]:
                with self.assertRaises(DecisionRequestError) as caught:
                    validate(value)
                self.assertEqual(caught.exception.path, "")
                self.assertEqual(caught.exception.code, "DECISION_" + code + "_REQUEST_INVALID")
            with self.assertRaises(DecisionRequestError) as caught:
                validate({})
            self.assertEqual(caught.exception.path, "/format")

    def test_deep_attributes_do_not_raise_the_process_recursion_limit(self):
        before = sys.getrecursionlimit()
        deep = {"leaf": True}
        for _ in range(900):
            deep = {"next": deep}
        value = request()
        value["attributes"] = deep
        self.assertIs(validate_decision_creation_request(value), value)
        self.assertIs(value["attributes"], deep)
        self.assertEqual(sys.getrecursionlimit(), before)

    def test_numeric_undefined_and_unicode_normalization_rejections(self):
        for scalar in [-0.0, 1.5, math.nan, math.inf, -math.inf, 9007199254740992]:
            value = request()
            value["attributes"] = {"value": scalar}
            with self.assertRaises(DecisionRequestError) as caught:
                validate_decision_creation_request(value)
            self.assertEqual(caught.exception.message, "attributesを正規化できません: canonical form は安全な整数だけを受け入れます。")
        for attributes, text in [({"value": UNDEFINED}, "canonical form に変換できない値です: undefined"), ({"e\u0301": 1, "é": 2}, "NFC 正規化後に重複する項目です: é"), ({"value": "\ud800"}, "canonical form は単独surrogateを含む文字列を受け入れません。")]:
            value = request()
            value["attributes"] = attributes
            with self.assertRaises(DecisionRequestError) as caught:
                validate_decision_creation_request(value)
            self.assertEqual(caught.exception.path, "/attributes")
            self.assertEqual(caught.exception.message, "attributesを正規化できません: " + text)

    def test_calendar_bounds_and_ecmascript_whitespace(self):
        for timestamp in ["0000-01-01T00:00:00Z", "2024-02-29T00:00:00Z", "2026-01-01T00:00:00.123456789123Z"]:
            value = request()
            value["recordedAt"] = timestamp
            self.assertIs(validate_decision_creation_request(value), value)
        for timestamp in ["2026-02-29T00:00:00Z", "2026-01-01T00:00:00+14:01", "0000-01-01T00:00:00+14:00"]:
            value = request()
            value["recordedAt"] = timestamp
            with self.assertRaises(DecisionRequestError) as caught:
                validate_decision_creation_request(value)
            self.assertEqual(caught.exception.message, "実在する日時と時間帯が必要です。")
        value = request()
        value["resultingRevision"] = "graph:x\u0085y"
        self.assertIs(validate_decision_creation_request(value), value)
        value["resultingRevision"] = "graph:x\u00a0y"
        with self.assertRaises(DecisionRequestError):
            validate_decision_creation_request(value)


if __name__ == "__main__":
    unittest.main()
