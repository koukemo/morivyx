---
type: Tutorial
title: PythonでYAMLの論理値を正規化する
description: 読取済みの文字列と項目名を正規化し、項目名の衝突と循環参照を見分ける。
---

# PythonでYAMLの論理値を正規化する

`normalize_yaml_logical_value` は、読取済みの文字列と辞書の項目名をUnicodeの正規化形式NFCにそろえます。
辞書と一覧は新しく作るので、元の値を保持したまま結果を確認できます。
バイト列から本文を取得する場合は、[文字復号の手順](python-yaml-source-decode.md)を参照してください。

![項目名の衝突と循環参照を区別して正規化する流れ](../diagrams/python-yaml-logical-values.png)

[図の生成元](../diagrams/python-yaml-logical-values.mmd)

## 入れ子の値を確認する

`packages/portable-core` でPython 3.14または3.15を起動し、次の例を実行します。
結合文字を使った項目名と値を渡し、合成済みの文字で結果を参照します。

```python
from yaml_logical_normalization_api import RangeError, normalize_yaml_logical_value

key = "e\u0301"
original = {key: ["か\u3099", 3, True, None]}
result = normalize_yaml_logical_value(original)
assert result == {"é": ["が", 3, True, None]}
assert original[key][0] == "か\u3099"
assert result["é"] is not original[key]

try:
    normalize_yaml_logical_value({key: 1, "é": 2})
except TypeError:
    print("項目名が重複しています")

loop = []
loop.append(loop)
try:
    normalize_yaml_logical_value(loop)
except RangeError:
    print("循環参照があります")
```

この例では2行のメッセージが表示されます。
最初の辞書では、正規化すると2つの項目名が同じになるため、一方の値を上書きする前に処理が停止します。
最後の一覧は自分自身を含むため、循環参照として扱います。

## 入力の範囲

文字列、数値、真偽値、`None`、一覧、文字列を項目名とする辞書を使います。
別の項目から同じ一覧を参照していても、循環していなければ項目ごとに独立した一覧を返します。
この関数はYAMLの本文を解析せず、ファイルの読取や保存も行いません。
