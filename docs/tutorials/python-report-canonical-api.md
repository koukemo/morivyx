---
type: Tutorial
title: Pythonで報告の正規化文字列を取得する
description: 意味差分、移行時の意味差分、追跡報告と外部成果物報告をPythonから正規化する。
---

# Pythonで報告の正規化文字列を取得する

報告をPythonの対応表として渡すと、正規化したJSON文字列を取得できます。
4入口とも入力全体を検査した後、最上位の `id` を出力から除きます。
呼び出し元の引数は保持されます。

![報告を入力し、検査を経て入口ごとの順序を持つ正規化文字列を得る流れ](../diagrams/python-report-canonical-api.png)

[図の生成元](../diagrams/python-report-canonical-api.mmd)

## 4入口を呼び出す

| Pythonの入口 | 出力の順序 |
| --- | --- |
| `semantic_diff.semantic_diff_canonical_json` | 比較キーで項目を並べ替える |
| `semantic_diff.migration_semantic_diff_canonical_json` | 移行時の差分項目を同じ規則で並べ替える |
| `trace_query.trace_report_canonical_json` | 経路を並べ替え、経路内の区間順序を保つ。欠落一覧は正規化して重複を除き、並べ替える |
| `external_comparison.external_artifact_report_canonical_json` | 外部成果物の一覧は入力順と重複を保つ |

リポジトリ直下で、Python 3.15を使って例を実行します。

```sh
PYTHONPATH=packages/portable-core python3.15 -B - <<'PY'
import json

from external_comparison import external_artifact_report_canonical_json
from semantic_diff import migration_semantic_diff_canonical_json, semantic_diff_canonical_json
from trace_query import trace_report_canonical_json

diff = {"id": "example", "entries": [
    {"kind": "entity_revised", "targetId": "b"},
    {"kind": "entity_added", "targetId": "a"},
]}
for entry in (semantic_diff_canonical_json, migration_semantic_diff_canonical_json):
    result = json.loads(entry(diff))
    assert list(result) == ["entries"]
    assert [row["targetId"] for row in result["entries"]] == ["a", "b"]

trace = {"paths": [], "missing": ["z", "a", "z"]}
assert json.loads(trace_report_canonical_json(trace))["missing"] == ["a", "z"]

artifacts = {"issues": [{"code": "second"}, {"code": "first"}]}
assert json.loads(external_artifact_report_canonical_json(artifacts))["issues"] == artifacts["issues"]
PY
```

## 拒否を確認する

意味差分と移行時の意味差分は、未知の種別や比較キーの重複を `PackageError` で報告します。
`code` と `path` から問題の種類と位置を取得できます。
正規化できない値や追跡報告の一覧の型に起因する拒否では `TypeError` を送出します。
たとえば最上位の `id` が `NaN` の場合は、`id` の除去より先に拒否します。

```sh
python3.15 -B -m unittest discover -s packages/portable-core -p test_report_canonical.py
```
