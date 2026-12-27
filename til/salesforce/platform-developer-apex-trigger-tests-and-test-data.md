# Platform デベロッパー 学習メモ：トリガーのテストとテストデータ

- 日付: 2026-12-27
- プロジェクト: なし

Salesforce 認定 Platform デベロッパー試験対策。
前回：[Apex トリガーと単体テスト](platform-developer-apex-triggers-and-tests.md)

## まとめ

- **今日やったこと**：Trailhead「Apex テスト」の残り 2 単元を終えた。商談がある取引先の削除を止めるトリガーをテストし、わざと壊す実験もした。
- **わかったこと**：カバー率は「その行が動いたか」だけを見る。正しいかどうかを確かめるのは Assert。
- **まだわからないこと**：`startTest` の役割と、`isTrue` / `isFalse` の選び方は復習する。`RandomContactFactory` は正解を見て合格したので、まだ見ないで書けていない。

## 1. トリガーをテストする

取引先を消すと、ひも付いた商談も一緒に消える。進行中の案件をうっかり消さないように、商談がある取引先は消せないようにするトリガーを使った。

### まず、トリガーなしで試した

開発者コンソールの Execute Anonymous で、取引先を消して、ごみ箱から戻した。

- 取引先を消すと、商談も一緒に消えた
- 取引先を戻すと、商談も一緒に戻った
- Execute Anonymous は、書いたコードをその場で 1 回だけ動かす場所。データは本当に残る

```apex
Account acct = [SELECT Id FROM Account WHERE Name = 'A社' AND IsDeleted = true LIMIT 1 ALL ROWS];
undelete acct;
```

`ALL ROWS` をつけると、ごみ箱の中も含めて探せる。

### トリガーの考え方

1. `before delete` で、消されそうなことに気づく
2. SOQL で、商談がある取引先かどうかを調べる
3. `addError()` で止める

`addError()` は、検索で取ってきたコピーではなく、`Trigger.oldMap` の中のレコードにつける。本当に消されようとしているのは、そちらだから。

### テストの形：やってみる → 結果をもらう → 期待どおりか見る

```apex
Database.DeleteResult result = Database.delete(acct, false);
Assert.isFalse(result.isSuccess());
```

- `delete acct;` だと、止められたときに例外が出て、確認まで進めない
- `Database.delete(対象, false)` なら、失敗しても例外で止まらず、結果を受け取れる
- 削除の結果は `DeleteResult`、登録と更新の結果は `SaveResult`

`isTrue` と `isFalse` は「この操作は、成功してほしい？」と考えて選ぶ。

- 成功してほしい → `isTrue`
- 失敗してほしい → `isFalse`

### Test.startTest / stopTest

ガバナ制限の回数を、新しい枠で数え直すためのもの。準備で使った `insert` の回数を、試したい処理に混ぜずに済む。トリガーのテストに必須ではない。

### わざと壊した実験

`addError()` の行をコメントにして、テストを動かした。

| | 正常 | 壊したとき |
|---|---|---|
| 取引先の削除 | 止まる | 消えてしまう |
| テスト | 合格 | 失敗 |
| カバー率 | 100% | 100% のまま |

テストがあれば、トリガーが壊れたことに気づける。カバー率だけでは気づけない。

### Challenge（合格）

姓が `INVALIDNAME` の取引先責任者を登録させないトリガーのテスト。
「実際に登録しようとして、結果を `result` に入れて、`isFalse` で確認する」。

```apex
@IsTest
static void testInvalidName() {
    Contact con = new Contact(LastName = 'INVALIDNAME');
    Database.SaveResult result = Database.insert(con, false);
    Assert.isFalse(result.isSuccess());
}
```

登録そのものが試したいことなので、準備では `insert` しない。

## 2. テストデータを作成する

テストが増えると、同じ準備を何度も書くことになる。準備だけを引き受けるクラス（テストデータファクトリ）を作ると、1 行で頼める。

```apex
List<Account> accts = TestDataFactory.createAccountsWithOpps(2, 3);
```

これで、取引先 2 社と、商談が全部で 6 件できる。

- `static` のメソッドは、`new` しなくても「クラス名.メソッド名」で呼べる
- `insert` は `for` の外に書く。中に書くと、200 社なら 200 回になって、DML の上限 150 回を超える
- 取引先を先に保存する。Id は、保存したときに初めてつくから

### 商談がない取引先のテストも足した

「商談がある取引先は止まる」だけだと、全部の取引先を止めるだめなトリガーでも合格してしまう。
商談がない取引先は消せることも、`isTrue` で確かめた。結果は 2 つとも合格。

### Challenge（合格）

頼まれた人数の取引先責任者を用意して返す `RandomContactFactory`。`insert` はせず、用意して渡すまでが仕事。正解を見て合格した。

## 3. 権限の書き方

| 書き方 | 見るところ |
|---|---|
| `with sharing` | どの行を見てよいか |
| `as user` / `WITH USER_MODE` | 行に加えて、どのオブジェクト・どの項目を使ってよいか |

- トリガーは、いつもシステムモードで動く
- API バージョン 67 からは、クラスの検索や保存は、書かなくても本人の権限が基本。古い問題集は、前の決まりのままのことがある

## 4. データモデリング（説明だけ読んだ）

| Salesforce | Excel でいうと |
|---|---|
| オブジェクト | シート（表） |
| 項目 | 列 |
| レコード | 行 |

自分で作ったオブジェクトや項目には `__c` がつく（`Property__c`、`Price__c`）。

## 今日まちがえたところ

| まちがい | 正しい形 | 理由 |
|---|---|---|
| `selsect` | `select` | つづりの間違い |
| `new Contact(Name = …)` | `LastName = …` | 取引先責任者の `Name` は自動で作られ、書き込めない |
| `InsertResult` | `SaveResult` | 登録と更新の結果は、まとめて `SaveResult` |
| 商談がない取引先で `isFalse` | `isTrue` | 消えてほしいので、成功を期待する |
| `startTest` はテストの合図 | 回数を数え直すもの | 確認問題で間違えた |

## まだやっていないこと

- 200 社をまとめて消すテスト
- 2 つ目の単元の確認問題
- `RandomContactFactory` を見ないで書く

## 次にやること

1. `startTest` と `isTrue` / `isFalse` の復習
2. 新しい Playground を作り、`Property` オブジェクトと価格の項目 `Price` を作る
3. コードで家を 1 軒登録する
4. 軽いテストのあと、Challenge（購入申し込みの `Offer` オブジェクト）

## 参考

- [Trailhead：Apex トリガーをテストする](https://trailhead.salesforce.com/ja/content/learn/modules/apex_testing/apex_testing_triggers)
- [Trailhead：Apex テストのテストデータを作成する](https://trailhead.salesforce.com/ja/content/learn/modules/apex_testing/apex_testing_data)
