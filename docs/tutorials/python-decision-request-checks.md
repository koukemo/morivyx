---
type: Tutorial
title: Pythonで判断の作成要求と改訂要求を検査する
description: 保存前に要求の項目を確認し、誤りがある場合に診断から対象の位置を特定する。
---

# Pythonで判断の作成要求と改訂要求を検査する

判断を作成するときは `validate_decision_creation_request` に、改訂するときは `validate_decision_revision_request` に要求を渡します。
どちらも検査に通ると、渡した辞書そのものを返します。
検査だけでは、指定した判断が既に存在するかどうかや、実行者に権限があるかどうかは分かりません。

![要求の種類を選び、検査した辞書か誤りの位置を確認する流れ](../diagrams/python-decision-request-checks.png)

[図の生成元](../diagrams/python-decision-request-checks.mmd)

## 作成と改訂の例を試す

`packages/portable-core` でPython 3.14または3.15を起動し、次の例を実行します。
作成要求では判断と変更に異なる識別子を使います。
改訂要求では判断の識別子を維持し、変更の識別子と改訂後の版を更新します。

```python
from uuid import uuid4
from decision_request_api import (
    DecisionRequestError,
    validate_decision_creation_request,
    validate_decision_revision_request,
)

creation = {
    "format": "morivyx.decision-creation-request/0.1",
    "decisionId": uuid4().urn,
    "attributes": {"title": "点検日を決める"},
    "changeSetId": uuid4().urn,
    "resultingRevision": "graph:1",
    "actor": uuid4().urn,
    "recordedAt": "2026-12-01T09:00:00Z",
}
assert validate_decision_creation_request(creation) is creation

revision = dict(creation, format="morivyx.decision-revision-request/0.1",
                attributes={"title": "点検日を金曜に変更する"},
                changeSetId=uuid4().urn, resultingRevision="graph:2",
                recordedAt="2026-12-02T09:00:00Z")
assert validate_decision_revision_request(revision) is revision

try:
    invalid = dict(revision, changeSetId=revision["decisionId"])
    validate_decision_revision_request(invalid, "request.yaml")
except DecisionRequestError as error:
    print(error.code, error.path)
```

最後の例では、判断と変更に同じ識別子を指定したため、次の診断が表示されます。

```text
DECISION_REVISION_REQUEST_INVALID request.yaml#/changeSetId
```

第2引数は診断の先頭に付けるパスです。
省略すると、この例では `/changeSetId` が位置として返ります。
関数はファイルを開かず、要求の保存、署名、採用も行いません。
