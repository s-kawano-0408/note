# Platform アプリケーションビルダー 学習メモ：苦手分野まとめ

- 日付: 2026-12-20
- プロジェクト: なし

## 試験の概要（公式試験ガイド SU '26 版）

- 問題数：選択式 60 問（採点対象外の問題が最大 5 問追加されることがある）
- 制限時間：105 分
- 合格点：**73%**（60 問中およそ 44 問）※以前は 63%
- 出題の基準：Summer '26 リリース時点の仕様

| 分野 | 配点 |
|---|---|
| ビジネスロジックとプロセス自動化 | 32% |
| データモデリングと管理 | 20% |
| Salesforce の基礎 | 18% |
| ユーザーインターフェース | 17% |
| アプリケーションのデプロイ | 13% |

## ここまでの成績

- 解いた問題：42 問
- 採点対象：40 問（選択肢が壊れていた 2 問を除く）
- 正解：36 問（**90%**）
- 間違い 4 問の内訳：デプロイ（Sandbox）3 問、自動化（数式・入力規則）1 問

## 苦手分野 1：Sandbox の選び方（デプロイ）

間違いの大半がここ。種類と操作の使い分けを覚え直す。

### Sandbox の種類（公式ヘルプ「Sandbox Licenses and Storage Limits by Type」）

| 種類 | 更新間隔 | データ容量 | ファイル容量 | コピーされるもの |
|---|---|---|---|---|
| Developer | 1 日 | 200 MB | 200 MB | メタデータのみ |
| Developer Pro | 1 日 | 1 GB | 1 GB | メタデータのみ |
| Partial Copy | 5 日 | 5 GB | 本番と同じ | メタデータ＋本番データの一部（テンプレート必須） |
| Full | 29 日 | 本番と同じ | 本番と同じ | メタデータ＋本番データ全部 |

### 判断のしかた

1. 本番データが必要（「本番データ」「現実的なデータ」など）
   → Developer / Developer Pro は外す（本番データが入らない）
   - 「UAT」「トレーニング」は、本番データが要るかどうかを問題文で確認する
2. 「一部のデータ」「5 GB 以内」「頻繁に更新（毎週など）」→ **Partial Copy**
3. 「全部のデータ」「本番と同じ環境」「性能テスト」→ **Full**（ただし更新は 29 日ごと）
4. 「毎日」「毎週」の更新が条件なら Full は外れる

### Developer と Developer Pro の違い

- メタデータの量は関係ない（どちらも全部コピーされる）
- 違いは自分で入れるテストデータを置ける量だけ
- Developer：個人の開発・単体テスト
- Developer Pro：開発・テスト用で、データを多めに入れたいとき（結合テスト、QA、トレーニングなど）

### 操作の使い分け

| 操作 | 内容 | キーワード |
|---|---|---|
| 作成 | 本番から新しい Sandbox を作る | |
| **クローン** | 既存の Sandbox をコピー元にして新しい Sandbox を作る | 「同じ状態の Sandbox を複数」「並行開発」「既存の Sandbox をもとに」 |
| 更新 | 既存の Sandbox をコピー元の最新状態で上書きする（数は増えない） | 「最新の状態にしたい」 |

- Partial Copy を何個も作っても同じ状態にはならない（作るたびに本番からコピーされ、本番のデータは日々変わる）
- Partial Copy / Full は有料オプションなので、数をそろえる用途には向かない

## 苦手分野 2：数式・入力規則の書き方（自動化）

考え方はわかっているが、記法で落としやすい。

### 選択リスト

- 選択リストはそのままでは文字として扱えない（「選択リスト値は特定の関数でのみサポートされています」エラー）
- 値を文字で表示する → `TEXT(項目)`
- 値が一致するか判定する → `ISPICKVAL(項目, "値")`
- `=` で直接比べるとエラー

### 親の項目を参照する（クロスオブジェクト数式）

- 標準のリレーション：`Account.Industry`
- カスタムのリレーション：参照項目の API 名の `__c` を `__r` に変える
  - 例：`Hotel__r.City__c`（`Hotel__c.City__c` は誤り）
- たどれるのは子 → 親（上方向）だけ。親から子の項目は参照できない
  - 親で子の値を使いたい → 積み上げ集計（主従関係のとき）かフロー

### 所有者がユーザーかキューか

- リード、ケース、カスタムオブジェクトの所有者はユーザーかキューのどちらか
- 所有者がユーザー → `Owner:User.Id` に値が入る
- 所有者がキュー → `Owner:Queue.Id` に値が入る
- 「キューが持っている」＝ `ISBLANK(Owner:User.Id)`
- 所有者が空になることはないので、`ISBLANK(Owner.Id)` は使えない
- 「新規作成時だけ」に絞るなら `ISNEW()` を組み合わせる

### 空チェック

| 目的 | 関数 | 返すもの |
|---|---|---|
| 空かどうか判定する | `ISBLANK` | TRUE / FALSE |
| 空なら代わりの値を出す | `BLANKVALUE(項目, 代わりの値)` | 値 |
| （古い関数） | `ISNULL` / `NULLVALUE` | 新しい数式では使わない |

- `IF` の条件には TRUE / FALSE を返すものしか入れられない（`BLANKVALUE` や `TEXT` は不可）
- 例：`IF(NOT(ISBLANK(Nickname__c)), Nickname__c, FirstName)`
- 同じ結果をもっと短く：`BLANKVALUE(Nickname__c, FirstName)`

### 文字の連結と改行

- つなげる → `&`
- 改行 → `BR()`
- 例：`Street__c & BR() & City__c & ", " & Planet__c`

### 積み上げ集計で使えない数式項目

- `NOW()` や `TODAY()` など、その場で値を算出する関数を含む数式項目
- 関連オブジェクトの項目（クロスオブジェクト参照）を含む数式項目
- 理由：積み上げ集計は子レコードが保存されたときに再計算される。子を保存しなくても値が変わる数式は、集計が古いまま残るため禁止されている
- `CASE`、`IF`、`TEXT` など、同じレコード内だけで計算する数式は使える
- 積み上げ集計は主従関係でのみ使える（参照関係ならフローなどで代用）

## 選択肢が壊れていた問題（本番で似た問題が出たとき用）

| テーマ | 覚えること |
|---|---|
| 親の選択リスト項目を子に表示 | `TEXT()` で囲み、親は `__r` で参照する |
| 作ったアプリをユーザーに使わせる | プロファイル（または権限セット）にアプリを割り当てる。ナビゲーション項目も追加する。カスタムタブが必要なのはカスタムオブジェクトを入れるときだけ |
| 複数の項目を 2 行で表示 | `&` でつなぎ、`BR()` で改行する |

## あとで確認すること

- Chatter の「ストリーム」と「不在」機能（正解したが理解があいまい）
- Agentforce による業務自動化（新しい試験範囲に入っているので別途学習）

## 参考

- [Platform App Builder 公式試験ガイド](https://help.salesforce.com/s/articleView?id=005298964&type=1)
- [Sandbox Licenses and Storage Limits by Type](https://help.salesforce.com/s/articleView?id=platform.data_sandbox_environments.htm&language=en_US&type=5)
- [Create, Clone, or Refresh a Sandbox](https://developer.salesforce.com/docs/platform/sfdx-dev/guide/sfdx-dev-create-clone-sandboxes.html)
- [Roll-Up Summary Field](https://help.salesforce.com/s/articleView?id=platform.fields_about_roll_up_summary_fields.htm&language=en_US&type=5)
- [Formulas Quick Reference](https://developer.salesforce.com/docs/atlas.en-us.salesforce_formulas_cheatsheet.meta/formula_cheatsheet.htm)
- [Cross-Object Owner Fields（Salesforce Developers Blog）](https://developer.salesforce.com/blogs/2013/06/cross-object-owner-fields-a-powerful-new-formula-option)
