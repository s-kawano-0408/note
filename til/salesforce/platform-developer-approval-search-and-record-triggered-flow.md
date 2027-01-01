# Platform デベロッパー 学習メモ：承認プロセス・検索・レコードトリガーフロー

- 日付: 2027-01-01
- プロジェクト: なし

Salesforce 認定 Platform デベロッパー試験対策。
前回：[データモデリング・数式と入力規則・データ管理](platform-developer-data-modeling-and-data-management.md)

## まとめ

- **今日やったこと**：「承認プロセスを使用してレコードを承認する」（Challenge 合格）と「認定の準備：開発者の基本事項」を終えた。検索、自動化とロジック、レコードトリガーフローは途中まで進めた。
- **わかったこと**：承認ステップが残っている間は、最終承認時のアクションは実行されない。トリガーしたレコード自身の更新には、保存前に動く高速項目更新を使う。
- **まだわからないこと**：メールアラートと送信メッセージの違い、SOQL と SOSL の使い分け、`static` と `final`、高速項目更新を選ぶ場面は、もう一度やる。

| モジュール | 進み具合 |
|---|---|
| 承認プロセスを使用してレコードを承認する | 完了（Challenge 合格） |
| 認定の準備：開発者の基本事項 | 完了 |
| 検索ソリューションの基礎 | 1 単元目の途中まで |
| 認定試験の準備：自動化、ロジック | 1 単元目の途中まで |
| レコードトリガーフロー | 2 単元目の説明まで |

## 1. 承認プロセス

| アクション | 実行されるタイミング |
|---|---|
| 申請時 | 承認を申請したとき。デフォルトでレコードがロックされる |
| 最終承認時 | 必要な承認がすべて終わったとき |
| 最終却下時 | 却下が確定したとき |
| 取り消し時 | 申請を取り下げたとき |

- 承認ステップが残っている間は、最終承認時のアクションは実行されない
- 入力条件：承認プロセスの対象になるレコードを決める条件
- `greater than 500` は、ちょうど 500 を含まない
- 最終承認時は、デフォルトでロックされたまま。編集できるようにするには解除に変える
- 承認者がロック中に編集できるかは、設定による

### アクションの種類

- メールアラート：**人**にメールを送る
- 送信メッセージ：**外部システム**に送る
- 項目自動更新：項目の値を変える
- ToDo：ユーザーに作業を割り当てる

## 2. 選択リスト

- Values は画面の表示、API Name はシステムが使う名前
- Apex には API Name を書く

## 3. 検索（SOQL と SOSL）

- SOQL：**データベース**を検索する
- SOSL：**検索インデックス**を検索する。データはトークンに分割されている
- 検索インデックスは、語順の違い、単数形と複数形、似た意味の語にも対応する

## 4. 試験の基本事項

- マルチテナント：多くの組織が同じリソースを共有する仕組み。そのためガバナ制限がある
- 宣言型（設定）でできることは宣言型で作り、できないときにプログラミング型（コード）を使う

## 5. Apex

- `final`：値をあとから変えられない

## 6. レコードトリガーフロー

| 最適化 | タイミング | 使う場面 |
|---|---|---|
| 高速項目更新 | 保存前 | トリガーしたレコード自身を更新する |
| アクションと関連レコード | 保存後 | 別のレコードの作成・更新、メール送信など |

- 「条件の要件に一致するようにレコードを更新したときのみ」を選ぶと、編集のたびに実行されるのを防げる

## もう一度やること

- [ ] メールアラートと送信メッセージの違い
- [ ] SOQL と SOSL の使い分け
- [ ] `static` と `final`
- [ ] 高速項目更新を選ぶ場面

## 次にやること

- 「レコードトリガーフローを構築する」の Challenge から

## 参考

- [Trailhead：承認プロセスを使用してレコードを承認する](https://trailhead.salesforce.com/ja/content/learn/modules/business_process_automation)
- [Trailhead：認定の準備：開発者の基本事項](https://trailhead.salesforce.com/ja/content/learn/modules/platform-developer-i-certification-prep-fundamentals-and-database-modeling)
- [Trailhead：検索ソリューションの基礎](https://trailhead.salesforce.com/ja/content/learn/modules/search_solution_basics)
- [Trailhead：認定試験の準備：自動化、ロジック](https://trailhead.salesforce.com/ja/content/learn/modules/platform-developer-i-certification-prep-logic-and-process-automation)
- [Trailhead：レコードトリガーフロー](https://trailhead.salesforce.com/ja/content/learn/modules/record-triggered-flows)
