---
type: Tutorial
title: Pythonでグラフの制約と変更履歴を個別に検査する
description: 関係の接続先と、変更前の要素や承認記録を使う診断を分けて確認する。
---

# Pythonでグラフの制約と変更履歴を個別に検査する

関係の接続先や件数を調べる場合は `validate_graph_constraints` を使います。
状態の変化、記録の出所、承認記録を調べる場合は `validate_phase7` を使います。
どちらも診断の一覧を返し、入力の変更や承認の実行は行いません。

![検査する内容に応じて入力を選び、診断の位置を確認する流れ](../diagrams/python-graph-diagnostics.png)

[図の生成元](../diagrams/python-graph-diagnostics.mmd)

## 接続先の種類を確認する

次の例は `packages/portable-core` でPython 3.14または3.15を使って実行できます。
関係 `r` は `a` から `b` へ向かいますが、最初の定義では接続先に別の種類を指定しています。

```python
from graph_constraint_api import validate_graph_constraints

elements = [
    {"kind": "entity", "id": "a", "type": "spec.node"},
    {"kind": "entity", "id": "b", "type": "spec.node"},
    {"kind": "relation", "id": "r",
     "attributes": {"source": "a", "predicate": "links", "target": "b"}},
]
rule = {"predicate": "links", "sourceTypes": ["spec.node"],
        "targetTypes": ["spec.other"], "minCount": 0, "maxCount": None}
first = {"relationTypes": [rule]}
second = {"relationTypes": [dict(rule, targetTypes=["spec.node"])]}
rows = validate_graph_constraints(elements, [first, second])
print(rows[0]["code"], rows[0]["elementId"], rows[0]["path"])
assert validate_graph_constraints(elements, [second, first]) == []
```

出力は `RELATION_TYPE_DISALLOWED r /target` です。
同じ述語の定義が複数ある場合は、最初に見つかった定義を使います。
第2引数には一覧か `collections.OrderedDict` を渡します。
通常の辞書を渡すと `TypeError` が発生します。

## 変更前の状態と承認記録を確認する

次の例では、以前の要素と現在の要素を同じ識別子で対応付けます。
記録の出所に方法がなく、承認済みの状態に対応する承認記録もありません。

```python
from validation_phase_7 import validate_phase7

item = {
    "id": "a", "type": "core.learning", "lifecycle": "deprecated",
    "reviewState": "approved", "revision": "r1",
    "provenance": {"method": "", "actor": "writer", "recordedAt": "2026-01-01"},
}
options = {"previousElements": [dict(item, lifecycle="active")], "approvals": []}
for row in validate_phase7([item], options):
    print(row["code"], row["path"])
```

```text
LIFECYCLE_TRANSITION /lifecycle
PROVENANCE_REQUIRED /provenance/method
APPROVAL_REQUIRED /reviewState
```

第2引数を省略すると、変更前の要素と承認記録は空の一覧として扱います。
明示的に `None` を渡すと `TypeError` が発生します。
診断が空でも、この検査だけで本人確認や記録全体の検証が完了したとは判断できません。
