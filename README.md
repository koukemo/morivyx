---
type: Project Overview
title: Morivyx 中核SDK
description: Node.jsとPythonの中核実装、Core仕様と適合検査を含むソース配布。
---

# Morivyx 中核SDK

人間の目標、意図、判断、知識、成果と観測の関係を、意味と由来を保って記録するための中核SDKです。
Node.jsのKernel、Pythonの独立した中核、Coreの仕様と適合検査を含みます。
版は`0.1.0`です。

## 使い始める

[Pythonの比較と診断の補助5入口](docs/tutorials/python-core-helper-api.md)では、既存モジュールから呼び出す実行例と、固定資料を使う確認方法を説明します。
[Pythonの検査値計算](docs/tutorials/python-digest-value-api.md)では、任意の接頭辞と論理値から検査値を求めます。
[Pythonで報告を正規化する手順](docs/tutorials/python-report-canonical-api.md)では、意味差分など4入口の使い方を説明します。
[PythonでYAML論理値の正規化を試す手順](docs/tutorials/python-yaml-logical-values.md)では、項目名の衝突と循環参照を区別できます。
[Pythonでグラフ制約と変更履歴の診断を試す手順](docs/tutorials/python-graph-diagnostics.md)では、制約と変更履歴の診断を別々に確認できます。
[Pythonで判断要求の検査を試す手順](docs/tutorials/python-decision-request-checks.md)では、保存前に要求の誤りを確認できます。

[Pythonで保存前の提案を比較する手順](docs/tutorials/python-proposal-review-file-api.md)では、正本のパスと提案から、操作ごとの前後と意味差分を保存せずに確認します。

[判断を保存して差分を確認するチュートリアル](docs/tutorials/getting-started.md)で、サンプルの準備から、別の保存先への判断の追加、差分とNode.js及びPythonでの読取まで試せます。
[自分のNode.jsアプリへ導入する手順](docs/tutorials/installed-node.md)で、配布アーカイブからの導入、公開APIとCLIの利用、固定した依存の再導入まで試せます。
Node.jsを導入せずに試す場合は、[Python単独の手順](docs/tutorials/python-only.md)を使えます。
[Pythonの実行例](docs/tutorials/python-decision.md#自分の正本から作成して更新する)では、自分の正本と要求から判断を作成して更新し、元を保持して新しい保存先へ出力できます。
Core 0.2 の Decision では、作成・更新要求の `attributes.statement` に「決めたこと」を記録できます。 [決定本文の入力例](docs/schema/morivyx-core-0-2.md)
[Pythonによる移行](docs/tutorials/python-migration.md)でも、自分の正本と明示した要求を検証し、本文と報告名を保持して新しい先へ保存できます。
[Pythonの全面的な移行保存](docs/tutorials/python-package-migration-writer.md)では、移行と変換先Schemaを照合し、再読取と再検証の後に新しい保存先へ確定します。
使い方を探す場合は、[利用手順の入口](docs/tutorials/README.md)から選べます。
[13形式の文字列変換](docs/tutorials/python-yaml-serialization.md)では、判断の要求とSchema定義を含む記録をPythonだけでYAMLへ変換できます。
[報告の読取と保存](docs/tutorials/python-report-file-api.md)もPythonだけで実行でき、既存の正本へ上書きせずに追加します。
[一つの記録ファイルの読取](docs/tutorials/python-yaml-file-api.md)では、任意の欠落と不正な表記を区別し、対応表を返します。
[パッケージの検査、索引と差分](docs/tutorials/python-package-file-api.md)では、正本をPythonだけで読み、概要、関係の索引と二つの版の差分を得られます。
[深いYAMLの読取と書出し](docs/tutorials/yaml-runtime-repair.md)では、通常設定のNode.jsで深い拡張値を保存し、旧資料との比較も実行できます。

## 含める機能

- ファイルで保存した正本の読取、検証、検査値と由来の照合。
- 関係の追跡、差分の比較、明示した変更と移行の計算。
- Node.jsとPythonによる出力及び明示した新規領域への保存と復旧。
- 読取専用の取込とプラグイン境界、既存の補助関数。

Pythonは、正本と台帳の構造及び検査値の検証、変更と移行の適用及び保存、取込結果の追加と改訂、取得成功と失敗の観測保存、拡張機能の境界、明示した子の起動と応答、コンテナ実行の条件照合及び取得から隔離変換への接続を対象とする47モジュールを公開しています。
各機能の利用手順に検証範囲を示します。
Node.jsの全機能の独立適合は未完了です。
本人認証済みの採用操作、鍵運用、実モデル、外部実行、連合と実機の試作、専用閲覧サイトは含めません。
既存SDKの読取専用の提案比較と承認照合を、実験用の採用経路の製品化と読み替えません。

## 導入と検査

Node.jsは`26.13.0`以上を使用します。
[最低版のセキュリティ上の根拠](docs/node-runtime.md)を保存しています。
開発用の選択版は`.nvmrc`と`.node-version`で`26.13.0`へ揃えています。
`nvm`を使う場合は、リポジトリ直下で`nvm install`と`nvm use`を実行します。
依存ライブラリの導入では、`.npmrc`の`engine-strict=true`により26.13.0未満を拒否します。
Pythonは`3.14`と`3.15`で検査します。
依存ライブラリの導入と一部の検査には`npm`と`Git`を使用します。

```sh
npm ci --prefix packages/kernel --ignore-scripts --no-audit --no-fund
npm test --prefix packages/kernel
node packages/kernel/src/cli.js --help
python3 -m unittest discover -s packages/portable-core -p 'test_*.py'
python3 tools/check-portable-vectors.py
```

[文書の形式と参照及び図の寸法の検査](docs/documentation-check.md)もローカルで実行できます。
[変更後の保守手順](CONTRIBUTING.md)では、選択したPythonでCore、補助ツール、Python、固定例と文書の6段階を一つの入口から確認できます。
[公開初版の互換検査](docs/first-public-package-compatibility.md)では、当時の正本と期待結果を固定し、現在の両実装による読取とPython単独の復旧を確認します。

Pythonの中核自体は標準機能だけを使い、Node.js、Gitと通信を呼び出しません。
Node.jsの配布物を作る場合は、次を使います。

```sh
npm pack ./packages/kernel --ignore-scripts
```

配布定義の`private`は、npmへの意図しない登録を防ぐため維持しています。
GitHubからのソース配布、ローカルでの導入と梱包は可能です。

## 仕様と表示

- [仕様の入口](docs/README.md)
- [Pythonの範囲](packages/portable-core/README.md)
- [文字の正規化とUnicodeの版](docs/unicode-normalization.md)
- [YAMLの文字とエスケープ](docs/yaml-source-characters.md)
- [YAMLの明示した項目名と長い項目名](docs/yaml-explicit-keys.md)
- [YAML項目名の長さの数え方](docs/yaml-key-length.md)
- [YAML項目名の禁止表記と直し方](docs/yaml-key-style.md)
- [YAML引用文字列の折り返しと正しい文字コード](docs/yaml-folding.md)
- [YAML配列の区切り空白と入れ子](docs/yaml-sequence-spacing.md)
- [YAMLの値を次の行へ分ける場合の字下げ](docs/yaml-separated-values.md)
- [ライセンス本文](LICENSE)と[権利表示](NOTICE)
- [外部依存の表示](THIRD_PARTY_NOTICES.md)
- [初版の同梱ファイルの由来と検査値](SOURCE-MANIFEST.json)

由来の一覧はタグ`v0.1.0`を作った時点の配布記録です。
その後の文書更新と実装例を含む現在の全ファイル一覧ではありません。
現在の`main`のNode.js最低要件は26.13.0で、既存のタグ`v0.1.0`の要件は変更していません。

同梱した独自コード、文書、図、Schemaと検証用データは`Apache-2.0`です。
外部由来の内容は元の条件を維持します。
仕様中の同梱対象外の資料と開発時の非公開リンクは、対象外と注記してリンクを外しています。
中核の仕様本文と実装の意味を変更するための処理ではありません。
開発時のGit履歴、閲覧一式、実測の生データは含めません。
保守責任者は`koukemo`です。
