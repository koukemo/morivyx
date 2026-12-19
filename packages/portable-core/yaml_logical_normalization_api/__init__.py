"""Normalize portable YAML logical values using the recorded NFC data."""

from record_validation import _revision_keys
from unicode_nfc import normalize_nfc


class RangeError(ValueError):
    """Cycle error reported by the reference logical-value normalizer."""


def _yaml_logical_children(value, target):
    if type(value) is list:
        for index, item in enumerate(value):
            yield item, target, index
        return
    for source_key in _revision_keys(value):
        key = normalize_nfc(source_key)
        if key in target:
            raise TypeError("NFC 正規化後に重複する項目です: " + key)
        yield value[source_key], target, key


def normalize_yaml_logical_value(value):
    """Normalize text and keys in lists and string-keyed dictionaries."""
    result = [None]
    stack = [(None, iter(((value, result, 0),)))]
    active = set()
    while stack:
        identity, children = stack[-1]
        child = next(children, None)
        if child is None:
            stack.pop()
            if identity is not None:
                active.remove(identity)
            continue
        current, target, key = child
        kind = type(current)
        if kind is str:
            target[key] = normalize_nfc(current)
        elif kind is dict or kind is list:
            identity = id(current)
            if identity in active:
                raise RangeError("循環参照を含む値は正規化できません。")
            active.add(identity)
            nested = {} if kind is dict else [None] * len(current)
            target[key] = nested
            stack.append((identity, _yaml_logical_children(current, nested)))
        elif current is None or kind in (bool, int, float):
            target[key] = current
        else:
            raise TypeError("YAMLの論理値ではありません。")
    return result[0]
