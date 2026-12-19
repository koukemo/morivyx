from copy import deepcopy
import unittest

from canonical import UNDEFINED
from validation_phase_7 import validate_phase7


class PhaseSevenTests(unittest.TestCase):
    def test_returns_diagnostics_in_phase_order_and_keeps_shared_provenance(self):
        provenance = {"method": "", "actor": "writer", "recordedAt": "2026-01-01"}
        element = {
            "id": "e\u0301",
            "type": "core.learning",
            "lifecycle": "deprecated",
            "reviewState": "approved",
            "revision": "r1",
            "provenance": provenance,
        }
        previous = dict(element, id="é", lifecycle="active")
        elements = [element]
        options = {"previousElements": [previous], "approvals": [{"id": "approval"}]}
        before = deepcopy((elements, options))

        diagnostics = validate_phase7(elements, options)

        self.assertEqual(
            [(row["code"], row["path"]) for row in diagnostics],
            [("LIFECYCLE_TRANSITION", "/lifecycle"), ("PROVENANCE_REQUIRED", "/provenance/method")]
            + [("PROVENANCE_REQUIRED", f"/approvals/approval/{field}") for field in (
                "actor", "targetId", "targetRevision", "operation", "scope", "approvedAt", "recordedAt",
            )]
            + [("APPROVAL_REQUIRED", "/reviewState")],
        )
        self.assertEqual((diagnostics[0]["elementId"], diagnostics[-1]["elementId"]), ("é", "é"))
        self.assertEqual((elements, options), before)
        self.assertIs(element["provenance"], provenance)
        self.assertIs(previous["provenance"], provenance)

    def test_default_and_first_rejection_are_distinct(self):
        self.assertEqual(validate_phase7([], UNDEFINED), [])
        self.assertEqual(validate_phase7([], {"previousElements": UNDEFINED, "approvals": UNDEFINED}), [])
        with self.assertRaisesRegex(TypeError, "^Cannot read properties of null \\(reading 'previousElements'\\)$"):
            validate_phase7(None, None)
        with self.assertRaisesRegex(TypeError, "^Cannot read properties of null \\(reading 'id'\\)$"):
            validate_phase7(None, {"previousElements": [None], "approvals": [None]})

    def test_strings_follow_reference_iteration_and_approval_filter(self):
        diagnostics = validate_phase7("\ud83d\ude00a", {"previousElements": "previous"})
        self.assertEqual([row["path"] for row in diagnostics], ["/provenance", "/provenance"])
        with self.assertRaisesRegex(TypeError, r"^approvals\.filter is not a function$"):
            validate_phase7([], {"approvals": "approval"})
