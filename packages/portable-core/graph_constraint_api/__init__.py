"""Validate Graph constraints from elements and an ordered collection of Schemas."""

from collections import OrderedDict, defaultdict
from math import isnan
from typing import NamedTuple

from canonical import (
    UNDEFINED,
    _helper_number,
    _helper_property as property_value,
    _helper_scalar_text,
    _helper_string,
    _helper_text as normalized_text,
)
from graph_validation import issue
from record_validation import _revision_truthy
from schema_validation import pointer

__all__ = ["validate_graph_constraints"]

_SPECIAL_PREDICATES = ("produces", "supported_by", "challenged_by")
_TYPED_ARRAYS = (bytes, bytearray)


class _RelationIndexes(NamedTuple):
    outgoing_predicates: dict
    relations_by_predicate: dict
    source_counts: dict
    target_counts: dict


def _key(value):
    """Keep types and object identities distinct in logical Map and Set keys."""
    if type(value) is str:
        return str, _helper_scalar_text(value)
    if type(value) in (int, float):
        number = _helper_number(value)
        return float, "NaN" if isnan(number) else number
    if value is None or value is UNDEFINED or type(value) is bool:
        return type(value), value
    return object, id(value)


def _iterable_values(collection, error):
    if type(collection) in (list, *_TYPED_ARRAYS):
        return collection
    if type(collection) is str:
        return _helper_scalar_text(collection)
    raise TypeError(error)


def _optional_iterable_values(collection):
    if collection is None or collection is UNDEFINED:
        return ()
    label = "object"
    if type(collection) is bool:
        label = "boolean " + _helper_string(collection)
    elif type(collection) in (int, float):
        label = "number " + _helper_string(collection)
    return _iterable_values(collection, f"{label} is not iterable (cannot read property Symbol(Symbol.iterator))")


def _includes(values, value, expression):
    if type(values) in (list, *_TYPED_ARRAYS):
        key = _key(value)
        return any(_key(item) == key for item in values)
    if type(values) is str:
        return _helper_scalar_text(_helper_string(value)) in _helper_scalar_text(values)
    property_value(values, "includes")
    raise TypeError(f"{expression}.includes is not a function")


def _id(record):
    return normalized_text(property_value(record, "id"))


def _relation_path(predicate):
    return pointer("/relations", _helper_scalar_text(_helper_string(predicate)))


def _definitions(schemas):
    if type(schemas) is OrderedDict:
        schema_values = schemas.values()
    elif type(schemas) in (list, *_TYPED_ARRAYS):
        schema_values = schemas
    else:
        property_value(schemas, "values")
        raise TypeError("schemas.values is not a function or its return value is not iterable")

    result = {}
    for schema in schema_values:
        for definition in _optional_iterable_values(property_value(schema, "relationTypes")):
            predicate = property_value(definition, "predicate")
            result.setdefault(_key(predicate), (predicate, definition))
    return result


def _element_groups(elements):
    groups = defaultdict(list)
    for element in _iterable_values(elements, "elements is not iterable"):
        element_id = property_value(element, "id")
        if type(element_id) is str:
            groups[normalized_text(element_id)].append(element)
    return groups


def _relation_records(elements):
    if type(elements) not in (list, *_TYPED_ARRAYS):
        raise TypeError("elements.filter is not a function")
    relations = (
        element for element in elements
        if property_value(element, "kind") == "relation"
        and type(property_value(element, "attributes")) in (dict, list, OrderedDict, *_TYPED_ARRAYS)
    )
    return sorted(relations, key=_id)


def _relation_parts(relation):
    attributes = property_value(relation, "attributes")
    return tuple(property_value(attributes, field) for field in ("source", "predicate", "target"))


def _relation_indexes(relations):
    result = _RelationIndexes(defaultdict(set), defaultdict(list), defaultdict(int), defaultdict(int))
    for relation in relations:
        source, predicate, target = _relation_parts(relation)
        source_id = normalized_text(source)
        predicate_key = _key(predicate)
        result.outgoing_predicates[source_id].add(predicate_key)
        result.relations_by_predicate[predicate_key].append(relation)
        result.source_counts[predicate_key, source_id] += 1
        result.target_counts[predicate_key, normalized_text(target)] += 1
    return result


def _entity_types(elements):
    entities = defaultdict(list)
    for index, element in enumerate(elements):
        if property_value(element, "kind") == "entity":
            entities[_key(property_value(element, "type"))].append((index, element))
    return entities


def _endpoints(relations, definitions, groups):
    for relation in relations:
        source, predicate, target = _relation_parts(relation)
        _, definition = definitions.get(_key(predicate), (None, UNDEFINED))
        if definition is UNDEFINED or not _revision_truthy(definition):
            continue
        for field, reference in (("source", source), ("target", target)):
            if reference is UNDEFINED or reference is None:
                continue
            reference_id = normalized_text(reference)
            candidates = groups.get(reference_id, ()) if type(reference) is str else ()
            if not candidates:
                yield issue("RELATION_TARGET_MISSING", 5, _id(relation), "/" + field, reference_id)
            elif len(candidates) == 1 and not _includes(
                property_value(definition, field + "Types"),
                property_value(candidates[0], "type"),
                "allowedTypes",
            ):
                yield issue("RELATION_TYPE_DISALLOWED", 5, _id(relation), "/" + field, reference_id)


def _cardinality(definitions, indexes, entities):
    for predicate_key, (predicate, definition) in definitions.items():
        if predicate in _SPECIAL_PREDICATES:
            continue
        types = _optional_iterable_values(property_value(definition, "sourceTypes"))
        sources = sorted(
            (entry for type_key in dict.fromkeys(map(_key, types)) for entry in entities.get(type_key, ())),
            key=lambda entry: entry[0],
        )
        for _, element in sources:
            element_id = _id(element)
            count = indexes.source_counts.get((predicate_key, element_id), 0)
            minimum = _helper_number(property_value(definition, "minCount"))
            maximum = property_value(definition, "maxCount")
            above_maximum = maximum is not None and count > _helper_number(maximum)
            if count < minimum or above_maximum:
                yield issue("RELATION_CARDINALITY", 5, element_id, _relation_path(predicate))


def _decision_evidence(elements, definitions, indexes):
    support, challenge = _key("supported_by"), _key("challenged_by")
    if support not in definitions and challenge not in definitions:
        return
    for decision in elements:
        if (
            property_value(decision, "kind") != "entity"
            or property_value(decision, "type") != "core.decision"
            or property_value(decision, "lifecycle") != "accepted"
        ):
            continue
        decision_id = _id(decision)
        outgoing = indexes.outgoing_predicates.get(decision_id, ())
        if support in definitions and support not in outgoing:
            yield issue("RELATION_CARDINALITY", 5, decision_id, "/relations/supported_by")
        attributes = property_value(decision, "attributes")
        has_review = type(attributes) is dict and "challengeReview" in attributes
        if challenge in definitions and challenge not in outgoing and not has_review:
            yield issue("RELATION_CARDINALITY", 5, decision_id, "/relations/challenged_by")


def _artifact_producers(elements, definitions, indexes):
    produces = _key("produces")
    if produces not in definitions:
        return
    _, definition = definitions[produces]
    if not _includes(property_value(definition, "targetTypes"), "core.artifact", "definition?.targetTypes"):
        return
    for artifact in elements:
        if property_value(artifact, "kind") != "entity" or property_value(artifact, "type") != "core.artifact":
            continue
        artifact_id = _id(artifact)
        if indexes.target_counts.get((produces, artifact_id), 0) > 1:
            yield issue("RELATION_CARDINALITY", 5, artifact_id, "/relations/produces")


def _duplicates(relations, definitions):
    groups = defaultdict(list)
    for relation in relations:
        source, predicate, target = parts = _relation_parts(relation)
        if all(type(value) is str for value in parts) and _key(predicate) in definitions:
            groups[tuple(map(normalized_text, parts))].append(relation)
    for group in groups.values():
        if len(group) >= 2:
            # The input to this pass is already sorted by the same stable key.
            first, second = group[:2]
            _, predicate, _ = _relation_parts(first)
            yield issue("RELATION_DUPLICATE", 6, _id(first), _relation_path(predicate), _id(second))


def _strong_components(nodes, adjacency):
    """Iterative Tarjan traversal in the source's component completion order."""
    indices, lowlinks = {}, {}
    stack, on_stack = [], set()

    def enter(node):
        indices[node] = lowlinks[node] = len(indices)
        stack.append(node)
        on_stack.add(node)
        return node, iter(adjacency.get(node, ()))

    for root in sorted(nodes):
        if root in indices:
            continue
        frames = [enter(root)]
        while frames:
            node, targets = frames[-1]
            target = next(targets, None)
            if target is not None:
                if target not in indices:
                    frames.append(enter(target))
                elif target in on_stack:
                    lowlinks[node] = min(lowlinks[node], indices[target])
                continue

            frames.pop()
            if frames:
                parent = frames[-1][0]
                lowlinks[parent] = min(lowlinks[parent], lowlinks[node])
            if lowlinks[node] == indices[node]:
                component = []
                while True:
                    member = stack.pop()
                    on_stack.remove(member)
                    component.append(member)
                    if member == node:
                        break
                yield sorted(component)


def _forbidden_cycles(definitions, groups, indexes):
    for predicate_key, (predicate, definition) in definitions.items():
        if property_value(definition, "cycle") != "forbidden":
            continue
        nodes, edges = set(), defaultdict(set)
        for relation in indexes.relations_by_predicate.get(predicate_key, ()):
            source, _, target = _relation_parts(relation)
            source_id, target_id = normalized_text(source), normalized_text(target)
            sources, targets = groups.get(source_id, ()), groups.get(target_id, ())
            if len(sources) != 1 or len(targets) != 1:
                continue
            if not _includes(property_value(definition, "sourceTypes"),
                             property_value(sources[0], "type"), "definition.sourceTypes"):
                continue
            if not _includes(property_value(definition, "targetTypes"),
                             property_value(targets[0], "type"), "definition.targetTypes"):
                continue
            nodes.update((source_id, target_id))
            edges[source_id].add(target_id)
        adjacency = {source: sorted(targets) for source, targets in edges.items()}
        for component in _strong_components(nodes, adjacency):
            first = component[0]
            if len(component) > 1 or first in edges.get(first, ()):
                related = component[1] if len(component) > 1 else first
                yield issue("CYCLE_FORBIDDEN", 6, first, _relation_path(predicate), related)


def validate_graph_constraints(elements=UNDEFINED, schemas=UNDEFINED):
    """Return ordered Graph diagnostics for a list or ordered mapping of Schemas."""
    definitions = _definitions(schemas)
    groups = _element_groups(elements)
    relations = _relation_records(elements)
    indexes = _relation_indexes(relations)
    entities = _entity_types(elements)
    return [
        *_endpoints(relations, definitions, groups),
        *_cardinality(definitions, indexes, entities),
        *_decision_evidence(elements, definitions, indexes),
        *_artifact_producers(elements, definitions, indexes),
        *_duplicates(relations, definitions),
        *_forbidden_cycles(definitions, groups, indexes),
    ]
