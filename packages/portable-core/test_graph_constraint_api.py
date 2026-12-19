from collections import OrderedDict
from copy import deepcopy
import unittest

from graph_constraint_api import validate_graph_constraints


def entity(identifier, element_type="spec.node"):
    return {"kind": "entity", "id": identifier, "type": element_type}


def link(identifier, source, target):
    return {"kind": "relation", "id": identifier, "attributes": {
        "source": source, "predicate": "links", "target": target,
    }}


def schema(*, targets=("spec.node",), **options):
    return {"relationTypes": [{
        "predicate": "links", "sourceTypes": ["spec.node"], "targetTypes": list(targets),
        "minCount": 0, "maxCount": None, **options,
    }]}


class GraphConstraintApiTests(unittest.TestCase):
    def test_schema_value_order_and_shared_references_are_preserved(self):
        rejected, accepted = schema(targets=("spec.other",)), schema()
        schemas = OrderedDict([("z", rejected), ("a", accepted), ("alias", rejected)])
        elements = [entity("a"), entity("b"), link("r", "a", "b")]
        before = deepcopy((elements, schemas))

        actual = validate_graph_constraints(elements, schemas)

        self.assertEqual(actual, [{
            "code": "RELATION_TYPE_DISALLOWED", "phase": 5,
            "elementId": "r", "path": "/target", "relatedId": "b",
        }])
        self.assertEqual(validate_graph_constraints(elements, [accepted, rejected]), [])
        self.assertEqual((elements, schemas), before)
        self.assertEqual(list(schemas), ["z", "a", "alias"])
        self.assertIs(schemas["z"], schemas["alias"])

    def test_cycles_follow_completion_order_and_do_not_recurse(self):
        edges = [("a", "b"), ("b", "a"), ("a", "c"), ("c", "d"), ("d", "c")]
        elements = [entity(key) for key in "abcd"] + [
            link(f"r{index}", source, target) for index, (source, target) in enumerate(edges)
        ]
        schemas = [schema(cycle="forbidden")]
        diagnostics = validate_graph_constraints(elements, schemas)
        self.assertEqual(
            [(row["code"], row["elementId"], row["relatedId"]) for row in diagnostics],
            [("CYCLE_FORBIDDEN", "c", "d"), ("CYCLE_FORBIDDEN", "a", "b")],
        )

        identifiers = [f"n{index:04d}" for index in range(1100)]
        long_cycle = [entity(key) for key in identifiers] + [
            link(f"r{index:04d}", key, identifiers[(index + 1) % len(identifiers)])
            for index, key in enumerate(identifiers)
        ]
        diagnostics = validate_graph_constraints(long_cycle, schemas)
        self.assertEqual([(row["elementId"], row["relatedId"]) for row in diagnostics], [("n0000", "n0001")])

    def test_invalid_schema_is_rejected_before_processing_elements(self):
        with self.assertRaisesRegex(TypeError, r"^Cannot read properties of undefined \(reading 'values'\)$"):
            validate_graph_constraints([None])
        with self.assertRaisesRegex(TypeError, r"^schemas\.values is not a function or its return value is not iterable$"):
            validate_graph_constraints([None], {"schema": schema()})
        with self.assertRaisesRegex(TypeError, r"^Cannot read properties of null \(reading 'id'\)$"):
            validate_graph_constraints([None], [schema()])
