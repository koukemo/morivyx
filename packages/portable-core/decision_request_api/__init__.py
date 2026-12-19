"""Read-only validation of Decision creation and revision requests.

Successful calls return the original request. The optional file_path only
prefixes diagnostics; these functions do not read, persist, authenticate,
authorize, adopt, or sign anything.
"""

import datetime as _datetime
import math as _math
import re as _re

from canonical import UNDEFINED
from unicode_nfc import normalize_nfc as _nfc

__all__ = ["DecisionRequestError", "UNDEFINED", "validate_decision_creation_request", "validate_decision_revision_request"]

_FIELDS = frozenset(("format", "decisionId", "attributes", "changeSetId", "resultingRevision", "actor", "recordedAt"))
_ID = _re.compile(r"urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
_TIME = _re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]+))?(Z|([+-])([0-9]{2}):([0-9]{2}))")
_INDEX = _re.compile(r"0|[1-9][0-9]*")
_SPACE = frozenset("\u0009\u000a\u000b\u000c\u000d\u0020\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff")
_SCALAR_ERROR = "canonical form は単独surrogateを含む文字列を受け入れません。"
_KEY_ERROR = "canonical form の対応表は列挙可能な文字列data propertyだけを受け入れます。"


class DecisionRequestError(ValueError):
    """A request diagnostic with the reference name, code, path and message."""

    def __init__(self, code, path, message):
        super().__init__(message)
        self.name = "PackageError"
        self.code = code
        self.path = path
        self.message = message


class _CanonicalError(ValueError):
    pass


def _keys(mapping):
    keys = list(mapping)
    if any(type(key) is not str for key in keys):
        raise _CanonicalError(_KEY_ERROR)
    indices = [key for key in keys if len(key) <= 10 and _INDEX.fullmatch(key) and int(key) < 4294967295]
    indexed = set(indices)
    return sorted(indices, key=int) + [key for key in keys if key not in indexed]


def _scalar(value):
    points, index = [], 0
    while index < len(value):
        point = ord(value[index])
        if 0xD800 <= point <= 0xDBFF:
            if index + 1 >= len(value) or not 0xDC00 <= ord(value[index + 1]) <= 0xDFFF:
                raise _CanonicalError(_SCALAR_ERROR)
            points.append(chr(0x10000 + ((point - 0xD800) << 10) + ord(value[index + 1]) - 0xDC00))
            index += 2
        elif 0xDC00 <= point <= 0xDFFF:
            raise _CanonicalError(_SCALAR_ERROR)
        else:
            points.append(value[index])
            index += 1
    return _nfc("".join(points))


def _check_date(value):
    match = _TIME.fullmatch(value)
    if match is None:
        return False
    groups = match.groups()
    year, month, day, hour, minute, second = map(int, groups[:6])
    translated_year = 400 + year % 400
    try:
        local = _datetime.datetime(translated_year, month, day, hour, minute, second)
    except ValueError:
        raise _CanonicalError("無効な日時です: " + value) from None
    offset_hour, offset_minute = int(groups[9] or 0), int(groups[10] or 0)
    if offset_minute > 59 or offset_hour > 14 or (offset_hour == 14 and offset_minute != 0):
        raise _CanonicalError("無効な時間帯です: " + value)
    offset = (offset_hour * 60 + offset_minute) * (-1 if groups[8] == "-" else 1)
    utc = local - _datetime.timedelta(minutes=offset if groups[7] != "Z" else 0)
    if not 0 <= utc.year + year - translated_year <= 9999:
        raise _CanonicalError("UTC変換後の年が4桁の範囲外です: " + value)
    return True


def _check_attributes(value):
    active, pending = set(), [("value", value)]
    while pending:
        operation, current = pending.pop()
        if operation == "leave":
            active.remove(current)
            continue
        if current is None or type(current) is bool:
            continue
        if type(current) is str:
            _check_date(_scalar(current))
            continue
        if type(current) in (int, float):
            if (type(current) is float and (not _math.isfinite(current) or not current.is_integer() or (current == 0 and _math.copysign(1, current) < 0))) or abs(current) > 9007199254740991:
                raise _CanonicalError("canonical form は安全な整数だけを受け入れます。")
            continue
        if current is UNDEFINED:
            raise _CanonicalError("canonical form に変換できない値です: undefined")
        if type(current) not in (dict, list):
            raise _CanonicalError("canonical form は論理値の対応表だけを受け入れます。")
        identity = id(current)
        if identity in active:
            raise _CanonicalError("canonical form は循環参照を受け入れません。")
        active.add(identity)
        pending.append(("leave", identity))
        if type(current) is list:
            pending.extend(("value", child) for child in reversed(current))
        else:
            normalized = {}
            for key in _keys(current):
                normalized_key = _scalar(key)
                if normalized_key in normalized:
                    raise _CanonicalError("NFC 正規化後に重複する項目です: " + normalized_key)
                normalized[normalized_key] = current[key]
            pending.extend(("value", normalized[key]) for key in reversed(sorted(normalized)))


def _validate(request, file_path, operation):
    if type(file_path) is not str:
        raise TypeError("file_path must be a string")
    code = "DECISION_" + operation.upper() + "_REQUEST_INVALID"
    label = "作成" if operation == "creation" else "更新"

    def invalid(path, message):
        location = file_path + "#" + path if file_path and path else file_path or path
        raise DecisionRequestError(code, location, message) from None

    def stable(value, path):
        if type(value) is not str or _ID.fullmatch(value) is None:
            invalid(path, "小文字のUUID版4 stable IDが必要です。")

    if type(request) is not dict:
        invalid("", "Decision" + label + "要求は対応表でなければなりません。")
    try:
        keys = _keys(request)
    except _CanonicalError:
        invalid("", "要求の項目名は文字列でなければなりません。")
    for key in keys:
        if key not in _FIELDS:
            invalid("/" + key.replace("~", "~0").replace("/", "~1"), "定義されていない項目です: " + key)
    kind = request.get("format", UNDEFINED)
    if type(kind) is not str or kind != "morivyx.decision-" + operation + "-request/0.1":
        invalid("/format", "対応していないDecision" + label + "要求形式です。")
    stable(request.get("decisionId", UNDEFINED), "/decisionId")
    attributes = request.get("attributes", UNDEFINED)
    if type(attributes) is not dict:
        invalid("/attributes", "attributesは対応表でなければなりません。")
    try:
        _check_attributes(attributes)
    except _CanonicalError as error:
        invalid("/attributes", "attributesを正規化できません: " + str(error))
    stable(request.get("changeSetId", UNDEFINED), "/changeSetId")
    if request["decisionId"] == request["changeSetId"]:
        invalid("/changeSetId", "DecisionとChangeSetには異なるstable IDが必要です。")
    revision = request.get("resultingRevision", UNDEFINED)
    if type(revision) is not str or not revision.startswith("graph:") or len(revision) == 6 or any(char in _SPACE for char in revision[6:]):
        invalid("/resultingRevision", "graph:で始まるGraphRevision IDが必要です。")
    stable(request.get("actor", UNDEFINED), "/actor")
    recorded = request.get("recordedAt", UNDEFINED)
    if type(recorded) is not str or _TIME.fullmatch(recorded) is None:
        invalid("/recordedAt", "RFC 3339形式の時刻が必要です。")
    try:
        _check_date(recorded)
    except _CanonicalError:
        invalid("/recordedAt", "実在する日時と時間帯が必要です。")
    return request


def validate_decision_creation_request(request=UNDEFINED, file_path=""):
    """Validate a creation request and return it without changing it."""
    return _validate(request, file_path, "creation")


def validate_decision_revision_request(request=UNDEFINED, file_path=""):
    """Validate a revision request and return it without changing it."""
    return _validate(request, file_path, "revision")
