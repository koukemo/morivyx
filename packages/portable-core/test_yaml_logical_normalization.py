import unittest

from yaml_logical_normalization_api import RangeError, normalize_yaml_logical_value


class YamlLogicalNormalizationTests(unittest.TestCase):
    def test_normalized_keys_do_not_overwrite_each_other(self):
        value = {"é": 1, "e\u0301": 2}
        with self.assertRaisesRegex(TypeError, "重複"):
            normalize_yaml_logical_value(value)
        self.assertEqual(value, {"é": 1, "e\u0301": 2})

    def test_list_cycle_is_rejected_without_changing_the_input(self):
        value = []
        value.append(value)
        with self.assertRaises(RangeError):
            normalize_yaml_logical_value(value)
        self.assertIs(value[0], value)

    def test_shared_children_are_copied_in_key_order(self):
        shared = ["e\u0301"]
        value = {"10": shared, "e\u0301": shared, "2": shared}
        normalized = normalize_yaml_logical_value(value)
        self.assertEqual(list(normalized), ["2", "10", "é"])
        self.assertEqual(list(normalized.values()), [["é"], ["é"], ["é"]])
        self.assertIsNot(normalized["2"], shared)
        self.assertIsNot(normalized["2"], normalized["10"])
        self.assertEqual(value["e\u0301"], ["e\u0301"])


if __name__ == "__main__":
    unittest.main()
