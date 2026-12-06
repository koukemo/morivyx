import copy
import json
import unittest

from canonical import UNDEFINED
from external_comparison import external_artifact_report_canonical_json
from schema_validation import PackageError
from semantic_diff import migration_semantic_diff_canonical_json, semantic_diff_canonical_json
from trace_query import trace_report_canonical_json


class ReportCanonicalTests(unittest.TestCase):
    def test_diff_order_and_root_id(self):
        report = {"id": "first", "entries": [{"kind": "entity_revised", "targetId": "b"},
                                              {"kind": "entity_added", "targetId": "a"}]}
        snapshot = copy.deepcopy(report)
        for entry in (semantic_diff_canonical_json, migration_semantic_diff_canonical_json):
            with self.subTest(entry=entry.__name__):
                result = ('{"entries":[{"kind":"entity_added","targetId":"a"},'
                          '{"kind":"entity_revised","targetId":"b"}]}')
                self.assertEqual(entry(report), result)
                self.assertEqual(entry({**report, "id": {"other": True}}, UNDEFINED), result)
                self.assertEqual(report, snapshot)

    def test_diff_validation_precedes_kind_and_duplicate_errors(self):
        for entry in (semantic_diff_canonical_json, migration_semantic_diff_canonical_json):
            with self.subTest(entry=entry.__name__):
                with self.assertRaisesRegex(TypeError, "安全な整数"):
                    entry({"id": float("nan"), "entries": [{"kind": "unknown"}]})
                with self.assertRaises(PackageError) as result:
                    entry({"entries": [{"kind": "unknown"}]})
                self.assertEqual((result.exception.code, result.exception.path),
                                 ("SEMANTIC_DIFF_KIND_UNKNOWN", "/entries/kind"))
                with self.assertRaises(PackageError) as result:
                    entry({"entries": [{"kind": "entity_added", "targetId": "é", "detail": 1},
                                       {"kind": "entity_added", "targetId": "e\u0301", "detail": 2}]})
                self.assertEqual((result.exception.code, result.exception.path),
                                 ("SEMANTIC_DIFF_ENTRY_DUPLICATE", "/entries/1"))

    def test_trace_projection_and_rejection(self):
        earlier = {"hops": [{"fromId": "a", "toId": "b"}]}
        later = {"hops": [{"fromId": "b", "toId": "c"}, {"fromId": "a", "toId": "b"}]}
        report = {"id": "trace", "paths": [later, {**earlier, "extra": "discarded"}, earlier],
                  "missing": ["z", "é", "e\u0301", "a"]}
        self.assertEqual(json.loads(trace_report_canonical_json(report)),
                         {"missing": ["a", "z", "é"], "paths": [earlier, earlier, later]})
        with self.assertRaisesRegex(TypeError, "expected a string"):
            trace_report_canonical_json({**report, "missing": [None]})
        with self.assertRaisesRegex(TypeError, "undefined"):
            trace_report_canonical_json({**report, "paths": [{**earlier, "extra": UNDEFINED}]})

    def test_external_order_and_non_records(self):
        report = {"id": "root", "artifact": {"id": "nested"}, "issues": [2, 1, 1]}
        self.assertEqual(external_artifact_report_canonical_json(report),
                         '{"artifact":{"id":"nested"},"issues":[2,1,1]}')
        self.assertEqual(external_artifact_report_canonical_json(False), "{}")
        self.assertEqual(external_artifact_report_canonical_json("ba"), '{"0":"b","1":"a"}')
        with self.assertRaisesRegex(TypeError, "surrogate"):
            external_artifact_report_canonical_json("😀")
        with self.assertRaisesRegex(TypeError, "undefined"):
            external_artifact_report_canonical_json()


if __name__ == "__main__":
    unittest.main()
