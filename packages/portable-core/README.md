---
type: Independent Implementation Guide
title: Pythonの中核実装
description: Pythonの標準機能を使う47個の単一ファイルと5パッケージで、記録の検査、保存、取込と診断を行う手順を示す。
---

# Pythonの中核実装

[YAMLのバイト列から本文を取り出す手順](../../docs/tutorials/python-yaml-source-decode.md)では、`yaml_authoring.decode_yaml_source` を使います。
ファイルを作成せずに、本文または拒否の理由を確認できます。

[保存前の提案を比較する手順](../../docs/tutorials/python-proposal-review-file-api.md)では、`proposal_review_api.prepare_proposal_review`を使います。
正本のパスと提案から、操作ごとの前後と意味差分を読み取り専用で計算します。

[比較と診断の補助5入口](../../docs/tutorials/python-core-helper-api.md)では、文字列と差分の比較、Schemaのキーと例外を既存モジュールから直接使います。
固定した1,945例で戻り値、例外と呼出前後の共通項目を照合します。
[検査値計算の実行例](../../docs/tutorials/python-digest-value-api.md)では、文字列とバイト列の接頭辞を使います。
[報告を正規化する実行例](../../docs/tutorials/python-report-canonical-api.md)では、報告4入口の戻り値と拒否を確認できます。
[PythonでYAML論理値の正規化を試す手順](../../docs/tutorials/python-yaml-logical-values.md)では、項目名の衝突と循環参照を区別できます。
[Pythonでグラフ制約と変更履歴の診断を試す手順](../../docs/tutorials/python-graph-diagnostics.md)では、制約と変更履歴の診断を別々に確認できます。
[Pythonで判断要求の検査を試す手順](../../docs/tutorials/python-decision-request-checks.md)では、保存前に要求の誤りを確認できます。

[判断を新しい正本へ保存する手順](../../docs/tutorials/python-decision-package-file-api.md)では、作成と改訂をファイルから直接実行します。
元の正本を保持し、一時保存、保存後の再検査と新しい保存先への確定をPythonの標準機能だけで行います。

[パッケージの検査、索引と差分](../../docs/tutorials/python-package-file-api.md)では、ファイルから直接呼べる三つの入口を使います。
既存の容量を制限した読取を保持し、固定1063例で結果、診断、読取順序と入力及び配置の保持を照合します。

[記録ファイルの読取](../../docs/tutorials/python-yaml-file-api.md)では、`yaml_authoring.read_yaml_record`を使います。
指定したファイルの対応表を返し、任意指定での欠落は`None`として区別します。
既存の文字列入口の制限を保持し、報告の検証と保存は別に行います。

[報告ファイルの読取と保存](../../docs/tutorials/python-report-file-api.md)では、`report_records.read_report`と`report_records.write_report`を使います。
既存の文字列の入口と制限を保持し、報告の読取と既存の正本への上書きしない追加を別の入口で行います。
固定1041例で診断と保存配置を照合し、Graphの意味、本人性と採用権限は別に確認します。

[取得結果を隔離変換へ渡す手順](../../docs/tutorials/python-network-import-container.md)では、取得と変換の許可を分け、生の応答から結果を再計算して照合します。
認証情報は取得側だけで使い、所有する接続と配置を終了します。

[コンテナ実行へ接続する手順](../../docs/tutorials/python-plugin-container.md)では、入力を複写して実行条件を照合し、結果の対応と後片付けを確認します。
模擬接続の申告との一致を扱い、実際のOS隔離と実認証の確認は別に残します。

[取得失敗の観測を保存する手順](../../docs/tutorials/python-import-availability.md)では、対象不在と取得不能を区別し、資料本文と現在の版を保持します。
以前の基準と時刻を照合し、観測と資料への関係を新しい正本へ保存します。

[資料を保持して取得成功の観測を保存する手順](../../docs/tutorials/python-import-presence.md)では、以前の基準と時刻を照合し、観測と関係を新しい正本へ追加します。
資料のローカル変更と外部結果の変化を記録し、資料本文と現在の版を保持します。

[再取込結果を改訂して保存する手順](../../docs/tutorials/python-import-snapshot-revision.md)では、以前の取込履歴と資料を照合します。
ローカル変更、同じ実行の重複と時刻の逆転を拒否し、元の正本を保持して新しい保存先へ確定します。

[取込結果を新しい正本へ保存する手順](../../docs/tutorials/python-import-snapshot-creation.md)では、要求検証、候補の準備、取込保存と汎用の変更適用をPythonだけで実行します。
一時出力の再検証後に新しい保存先へ確定し、元の正本を保持します。

[GitHub取込と再取込評価の手順](../../docs/tutorials/python-github-import.md)では、取得済み応答の変換、許可を照合した順次取得とローカル変更の評価をPythonだけで実行します。
実認証とGraphへの採用は別に確認します。

[Figma取込と再取込比較の手順](../../docs/tutorials/python-figma-import.md)では、取得済み本文の変換、許可を照合した取得と標準入出力応答をPythonだけで実行します。
時間制限と後片付けを扱い、実認証と外部操作の許可は別に確認します。

[既存の台帳へ追記する手順](../../docs/tutorials/python-ledger-store.md)では、承認、変更一覧と移行記録をPythonだけで保存します。
同じ識別子の排他的な処理、上書きしない確定と保存後の照合を行い、本人性と採用権限は別に確認します。

[全面的な移行結果を新しい保存先へ書く手順](../../docs/tutorials/python-package-migration-writer.md)では、`write_migrated_package`で移行と変換先を検証して保存します。
既存の移行計画とは別の入口で、元の正本を保持し、再読取と所有した配置の後片付けを確認します。

[拡張機能の宣言を検査する手順](../../docs/tutorials/python-plugin-manifest.md)では、宣言構造と機能の取得をPythonだけで行います。
宣言の検査は、実際の権限の付与と拡張機能の起動から分けます。

[実行側の許可情報へ照合する手順](../../docs/tutorials/python-plugin-host-policy.md)では、要求する権限の包含と資源上限を静的に照合します。
実際の権限の付与と制限の強制は行いません。

[要求と結果を検査する手順](../../docs/tutorials/python-plugin-messages.md)では、メッセージの形式、宣言への一致と要求への対応を確認します。
形式が正しい失敗応答の受理を、処理の成功と取り違えません。

[実行情報を生成して子を起動する手順](../../docs/tutorials/python-plugin-runtime.md)では、信頼する実行物を明示し、時間と標準出力及び標準エラーの合計を制限します。
OSの権限の隔離と子孫の全面的な制御は行いません。

[配布物のバイト列を照合する手順](../../docs/tutorials/python-plugin-supply-chain.md)では、本体と付属物の取得済みの内容を独立した固定値へ照合します。
欠落と不一致を区別しますが、署名の有効性と配布元の真正性は検証しません。

[応答側を作る手順](../../docs/tutorials/python-plugin-stdio.md)では、要求を複写して検証と処理へ渡し、上限付きの結果又は固定した診断を返します。
PythonとNode.jsの両方の起動側から、同じ合成した応答側へ接続できます。

[ローカル取込と再取込判定の手順](../../docs/tutorials/python-repository-import.md)では、ファイルのバイト列を取得し、外部の変更とローカル変更の衝突を区別します。
実際の取込応答側を両方の起動側から呼べますが、ファイル差替えの競合とOSの隔離は実証しません。

[OpenAPI取込と再取込比較の手順](../../docs/tutorials/python-openapi-import.md)では、与えたJSON文書から操作を選び、全文の検査値と情報損失を返します。
欠落の主張も再計算しますが、参照先の取得と操作の実行は行いません。

[Graphの版を示す記録の検査](../../docs/tutorials/python-graph-revision.md)では、元ファイル位置を診断へ結び付け、固定2644例で結果を照合します。
記録の構造の検査であり、Graph全体の整合と認可は別に確認します。

最初に試す場合は、[Python単独の手順](../../docs/tutorials/python-only.md)を使えます。
[Node.jsとPythonの選び方](../../docs/tutorials/README.md#実行環境を選ぶ)で、既存データの読取、サンプルの準備と新しい保存先への書込に必要な環境を比較できます。
Node.jsで保存した正本をPythonで確認する例は、[判断の保存と差分の手順](../../docs/tutorials/getting-started.md)にあります。
[Pythonだけで判断を作成して更新する手順](../../docs/tutorials/python-decision.md)では、候補の準備、適用と検証を分け、新しい保存先へ復旧します。
[Pythonだけで判断をMarkdownへ出力する手順](../../docs/tutorials/python-decision-markdown.md)では、元を保持して人が読む本文と検査値を生成します。
[Pythonだけで正本を移行する手順](../../docs/tutorials/python-migration.md)では、元の実ファイルと明示した要求を照合し、新しい保存先へ復旧します。

`package_records.read_package_file_sources(directory)`は、検査済みの相対パスとUTF-8本文の対応表を返します。
`read_package`と同じ安全な読取と記録構造の検証を使い、YAMLの表記と報告の別名を保持します。
従来の`write_package_files(read_package(directory))`は論理値を再出力するため、本文の表記と報告名を正規化する別の操作です。
実SchemaとGraph制約の検査には`validate_package_files(files)`、移行には`plan_package_migration`も明示して使います。
本人性の確認と同時変更の全面的な排除を、この読取関数の成功から判断しません。

Coreの読取、記録と検査値、Graphの検証と索引、関係の追跡、差分と明示した変更の計算、出力と新規領域への復旧を行います。
正本一式は明示した新しい保存先へ復旧し、既存の台帳への記録の追加には`ledger_store.py`の三つの関数を明示して使います。
明示した変更一覧の適用と新しい正本への保存には、`package_apply.write_applied_package`も使えます。
拡張機能の配布物の取得、本人認証と署名付き採用は、この一式の対象ではありません。
信頼する実行物を明示した子の起動は扱いますが、OSの権限の隔離と実通信の実証は行いません。

標準機能だけを使い、Node.jsとGitの起動及び外部部品の導入を必要としません。
Figmaの実取得を明示した場合は通信を行い、契約、認証と対象の許可を別に確認します。
起動する実行物の必要条件は別に確認します。
文字の正規化には、同じフォルダーの`unicode_nfc.py`に同梱したUnicode 16.0.0の表を使います。
別の場所へ持ち運ぶ場合も、必要な共通モジュールを含めてフォルダーごとコピーします。
詳しくは[文字の正規化とUnicodeの版](../../docs/unicode-normalization.md)を参照してください。
YAMLは[明示した文字列項目名と長い項目名](../../docs/yaml-explicit-keys.md)も読み書きします。
`?`と`:`の位置を確認し、長い項目名は必要な場合だけ明示表記で書き出します。
[一行の項目名の長さ](../../docs/yaml-key-length.md)は、引用符、エスケープと区切り空白を含めた1024 Unicode符号位置以内に制限します。
Node.jsのすべての機能と入力範囲への完全な適合を認定する説明ではありません。
[配列の区切り空白と入れ子](../../docs/yaml-sequence-spacing.md)は実際の幅で扱い、引用符内の空白と検査値を保持します。
[次の行へ分けた値](../../docs/yaml-separated-values.md)は単独の値と集合を区別し、引用文字列の継続行も親を基準に読みます。

リポジトリ直下で次を実行します。

```sh
python3 -m unittest discover -s packages/portable-core -p 'test_*.py'
python3 tools/check-portable-vectors.py
```

固定例の検査は24例と16操作を対象とし、入力と期待結果は`fixtures/portable-cli-vectors.json`です。
履歴と移行、追跡及び新規領域への復旧も、個別の単体検査で確認します。
試作の提案確認、採用と証拠保存の4モジュールは同梱しません。

[仕様の入口](../../docs/README.md)と[外部依存の表示](../../THIRD_PARTY_NOTICES.md)を参照してください。

## 13形式の記録を文字列へ変換する

Node.js側の深い記録の処理を修正した後も、Python製品と既存の関数の制限は保持します。
旧695例、1041例、5045例と1063例は上書きせず、修正版のソースを追加の照合資料で確認します。
[通常設定で深い記録を試す手順](../../docs/tutorials/yaml-runtime-repair.md)に、版の区別と再検証方法を示します。

`yaml_records.serialize_yaml_record`は、判断の作成要求と改訂要求、Schema定義を含む13形式をYAML文字列へ変換します。
ファイルへの書込と意味の検証は行いません。
既存の`write_yaml`は10形式と既存の制限を保持します。

```python
from yaml_records import serialize_yaml_record

source = serialize_yaml_record({"format": "morivyx.schema/0.1"})
assert source == 'format: "morivyx.schema/0.1"\n'
```

必須項目の意味を検証する入口ではないため、この最小例も変換できます。
実際の採用と保存の前には、用途に対応する検証を呼び出します。
表現できない入力は`ValidationError`の`code`と`path`で確認できます。
固定695例で元の出力文字列、拒否の種類と位置及び入力の保持を照合します。
これは全入力の適合証明ではありません。
