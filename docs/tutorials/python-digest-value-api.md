---
type: Tutorial
title: Pythonで任意の接頭辞から検査値を計算する
description: 接頭辞と論理値から検査値を計算し、呼び出しの結果を確かめる。
---

# Pythonで任意の接頭辞から検査値を計算する

既存の `canonical` モジュールから `digest_value` を呼び出します。
文字列またはバイト列の接頭辞と、対応表、配列、文字列、安全な整数、真偽値または `None` を渡せます。

リポジトリのルートで実行します。

```sh
cd packages/portable-core
python3.15 -B - <<'PY'
from canonical import digest_value

value = {"active": True, "count": 2}
print(digest_value("example:v1", value))
assert digest_value("é", value) == digest_value(b"\xe9", value)
PY
```

戻り値は `sha256:` に続く16進数です。
文字列の接頭辞は UTF-16 の各要素の下位1バイトを使い、バイト列はその内容を使います。
接頭辞と正規化した論理値の間には、値が0の1バイトを入れます。

接頭辞の型を先に検査します。
接頭辞の型が対象外なら、`TypeError` の `code` は `ERR_INVALID_ARG_TYPE` です。
値を省いた場合、循環参照がある場合、または NFC 正規化後に同じ項目名がある場合も `TypeError` になります。
`None` は論理値の一つです。

Python 3.14 と3.15で、入力1,269例の戻り値、例外、引数と一時領域の前後を照合しました。

## 固定資料と照合する

リポジトリのルートで、ロックファイルに記録された依存物を導入します。
次に、同梱した入力と元実装の観測を確認し、各 Python の実行結果を照合します。

```sh
npm ci --prefix packages/kernel --ignore-scripts --no-audit
node tools/python-digest-value-vectors.mjs --check
node tools/python-digest-value-conformance.test.mjs \
  --python "$(python3.14 -c 'import sys; print(sys.executable)')" --check
node tools/python-digest-value-conformance.test.mjs \
  --python "$(python3.15 -c 'import sys; print(sys.executable)')" --check
```

![接頭辞と値から検査値を求める手順](../diagrams/python-digest-value-api.png)

[図の生成元](../diagrams/python-digest-value-api.mmd)
