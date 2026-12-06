"""Capture Python digest observations from input vectors only."""

import inspect
import json
import math
import os
from pathlib import Path
import runpy
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/portable-core"))
from canonical import UNDEFINED, digest_value


def materialize(value, recipe):
    if type(value) is list:
        return [materialize(child, recipe) for child in value]
    if type(value) is not dict:
        return value
    if "$fixture" in value:
        return -math.inf if value["$fixture"] == "negative-infinity" else recipe(value)
    return {key: materialize(child, recipe) for key, child in value.items()}


def run_case(specification, helpers):
    args = materialize(specification["args"], helpers["materialize"])
    observe, layout = helpers["observe"], helpers["layout"]
    with tempfile.TemporaryDirectory(prefix="morivyx-digest-value-") as directory:
        root = os.path.realpath(directory)
        cwd, mask = os.getcwd(), os.umask(0o022)
        try:
            os.chdir(root)
            before, files_before = observe(args, root), layout(root)
            awaitable = False
            try:
                result = digest_value(*args)
            except Exception as error:
                outcome = {
                    "ok": False,
                    "name": type(error).__name__,
                    "message": observe(str(error), root),
                    "code": observe(getattr(error, "code", UNDEFINED), root),
                    "path": observe(getattr(error, "path", UNDEFINED), root),
                }
            else:
                awaitable = inspect.isawaitable(result)
                assert not awaitable, "digest_value returned an awaitable"
                is_object = type(result) in (dict, list, bytes, bytearray)
                aliases = [index for index, argument in enumerate(args) if is_object and result is argument]
                outcome = {"ok": True, "value": observe(result, root), "returnAliases": aliases}
            return {
                "id": specification["id"],
                "function": "digestValue",
                "awaitable": awaitable,
                "outcome": outcome,
                "argumentsBefore": before,
                "argumentsAfter": observe(args, root),
                "filesystemBefore": files_before,
                "filesystemAfter": layout(root),
                "pythonCall": {"module": digest_value.__module__, "symbol": digest_value.__name__},
            }
        finally:
            os.chdir(cwd)
            os.umask(mask)


def reject_constant(_token):
    raise ValueError("input contains a non-JSON number")


def unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate input member")
        result[key] = value
    return result


def capture():
    assert sys.version_info[:2] in ((3, 14), (3, 15)), "Python 3.14 or 3.15 required"
    path = ROOT / "packages/portable-core/fixtures/digest-value-vectors.json"
    with path.open("rb") as stream:
        source = stream.read(2 * 1024 * 1024 + 1)
    assert len(source) <= 2 * 1024 * 1024, "input exceeds the byte limit"
    vectors = json.loads(source, object_pairs_hook=unique_members, parse_constant=reject_constant)
    assert set(vectors) == {"format", "count", "cases"}
    assert vectors["format"] == "morivyx.digest-value-vectors/1"
    assert vectors["count"] == len(vectors["cases"]) == 1269
    ids = set()
    for case in vectors["cases"]:
        assert set(case) == {"id", "args"} and type(case["id"]) is str and type(case["args"]) is list
        assert case["id"] not in ids
        ids.add(case["id"])
    helpers = runpy.run_path(str(Path(__file__).with_name("python-core-helper-driver.py")))
    observations = [run_case(case, helpers) for case in vectors["cases"]]
    return {
        "format": "morivyx.function-direct-observations/1",
        "runtime": "python",
        "version": ".".join(map(str, sys.version_info[:3])),
        "count": len(observations),
        "observations": observations,
    }


if __name__ == "__main__":
    assert sys.argv[1:] == ["--capture"]
    print(json.dumps(capture(), ensure_ascii=True, separators=(",", ":")))
