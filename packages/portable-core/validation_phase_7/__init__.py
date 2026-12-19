"""Validate Phase 7 lifecycle, provenance, and approval diagnostics."""

from collections import defaultdict

from canonical import (
    UNDEFINED,
    _helper_property as property_value,
    _helper_scalar_text,
    _helper_text as normalized_text,
)
from graph_validation import APPROVAL_FIELDS, TRANSITIONS, issue

__all__ = ["validate_phase7"]

PROVENANCE_FIELDS = ("method", "actor", "recordedAt")


def _items(value, name):
    if type(value) is list:
        return value
    if type(value) is str:
        return _helper_scalar_text(value)
    raise TypeError(f"{name} is not iterable")


def _missing_fields(record, fields):
    missing = []
    for field in fields:
        value = property_value(record, field)
        if type(value) is not str or not value:
            missing.append(field)
    return missing


def _lifecycle_diagnostics(elements, previous_elements):
    groups = defaultdict(list)
    for element in _items(previous_elements, "elements"):
        element_id = property_value(element, "id")
        if type(element_id) is str:
            groups[normalized_text(element_id)].append(element)
    previous_by_id = {key: group[0] for key, group in groups.items() if len(group) == 1}

    for element in _items(elements, "elements"):
        element_type = property_value(element, "type")
        element_id = normalized_text(property_value(element, "id"))
        previous = previous_by_id.get(element_id)
        if type(element_type) is not str or element_type not in TRANSITIONS:
            continue
        if previous is None or property_value(previous, "type") != element_type:
            continue
        before = property_value(previous, "lifecycle")
        after = property_value(element, "lifecycle")
        if type(before) is not str or type(after) is not str:
            continue
        before, after = _helper_scalar_text(before), _helper_scalar_text(after)
        if before != after and f"{before}:{after}" not in TRANSITIONS[element_type]:
            yield issue("LIFECYCLE_TRANSITION", 7, element_id, "/lifecycle")


def _element_provenance_diagnostics(elements):
    for element in _items(elements, "elements"):
        provenance = property_value(element, "provenance")
        element_id = normalized_text(property_value(element, "id"))
        if type(provenance) is not dict:
            yield issue("PROVENANCE_REQUIRED", 7, element_id, "/provenance")
            continue
        for field in _missing_fields(provenance, PROVENANCE_FIELDS):
            yield issue("PROVENANCE_REQUIRED", 7, element_id, f"/provenance/{field}")


def _approval_provenance_diagnostics(approvals):
    for approval in _items(approvals, "approvals"):
        missing = _missing_fields(approval, APPROVAL_FIELDS)
        if not missing:
            continue
        approval_id = normalized_text(property_value(approval, "id"))
        target_id = normalized_text(property_value(approval, "targetId"))
        for field in missing:
            yield issue("PROVENANCE_REQUIRED", 7, target_id,
                        f"/approvals/{approval_id}/{field}", approval_id)


def _approval_target(approval):
    return normalized_text(approval["targetId"]), normalized_text(approval["targetRevision"])


def _applicable_targets(approvals):
    if type(approvals) is not list:
        raise TypeError("approvals.filter is not a function")
    valid = [approval for approval in approvals if not _missing_fields(approval, APPROVAL_FIELDS)]
    by_id = {normalized_text(approval.get("id")): approval for approval in valid}
    revoked = set()
    for revocation in valid:
        revokes = revocation.get("revokes")
        if revocation["operation"] != "revoke" or type(revokes) is not str:
            continue
        granted = by_id.get(normalized_text(revokes))
        if granted is not None and _approval_target(granted) == _approval_target(revocation):
            revoked.add(normalized_text(granted.get("id")))

    return {
        _approval_target(approval)
        for approval in valid
        if normalized_text(approval.get("id")) not in revoked
        and approval["operation"] == "approve"
        and approval["scope"] == "single-revision"
    }


def _required_approval_diagnostics(elements, approvals):
    applicable = _applicable_targets(approvals)
    for element in _items(elements, "elements"):
        if property_value(element, "reviewState") != "approved":
            continue
        target = (
            normalized_text(property_value(element, "id")),
            normalized_text(property_value(element, "revision")),
        )
        if target not in applicable:
            yield issue("APPROVAL_REQUIRED", 7, target[0], "/reviewState")


def validate_phase7(elements=UNDEFINED, options=UNDEFINED):
    """Return diagnostics in Phase 7 order without changing the logical inputs."""
    if options is UNDEFINED:
        options = {}
    previous = property_value(options, "previousElements")
    approvals = property_value(options, "approvals")
    if previous is UNDEFINED:
        previous = []
    if approvals is UNDEFINED:
        approvals = []

    return [
        *_lifecycle_diagnostics(elements, previous),
        *_element_provenance_diagnostics(elements),
        *_approval_provenance_diagnostics(approvals),
        *_required_approval_diagnostics(elements, approvals),
    ]
