---
type: Tutorial
title: PythonでYAMLのバイト列から本文を取り出す
description: ファイルを作成せずに本文を取得し、入力を拒否した場合のコードとパスを確認する。
---

# PythonでYAMLのバイト列から本文を取り出す

メモリ上のバイト列には `yaml_authoring.decode_yaml_source` を使います。
第1引数は `bytes`、第2引数は診断に表示するパスを表す `str` です。
指定したパスのファイルは開きません。

![バイト列を検査し、本文または拒否の理由を返す流れ](../diagrams/python-yaml-source-decode.png)

[図の生成元](../diagrams/python-yaml-source-decode.mmd)

## 本文と拒否の理由を確認する

`packages/portable-core` でPython 3.14または3.15を起動し、次の例を実行します。

```python
from schema_validation import ValidationError
from yaml_authoring import decode_yaml_source

path = "sample.yaml"
text = decode_yaml_source('name: "桜"\n'.encode("utf-8"), path)
assert text == 'name: "桜"\n'

try:
    decode_yaml_source(b"---\nname: x\n", path)
except ValidationError as error:
    print(error.code, error.path)
```

最初の入力では、末尾の改行を含めて元の文字列を取得できます。
次の入力は文書の開始を示す行を含むため、`PACKAGE_AUTHORING_PROFILE_INVALID sample.yaml` と表示されます。

## この処理が確認する範囲

UTF-8として読めない入力、先頭のバイト順マーク、復帰文字、タブ、末尾の改行がない入力、末尾の空行などを拒否します。
行頭の指示行や文書の区切りも拒否します。
引数の型が異なる場合は `TypeError` が発生します。

この関数は文字列を返します。
本文を項目ごとに解釈したり、記録の構造を検査したりする処理は含みません。
保存済みのファイルから記録を読む場合は、[Pythonの利用手順](../../packages/portable-core/README.md)を参照してください。
