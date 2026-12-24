# Platform デベロッパー 学習メモ：Apex トリガーと単体テスト

- 日付: 2026-12-24
- プロジェクト: なし

Salesforce 認定 Platform デベロッパー試験対策（目標：2027 年 3 月 13 日）。
前回：[Apex の基本と SOQL・SOSL](platform-developer-apex-basics.md)

## ここまでの進み具合

| 内容 | 結果 |
|---|---|
| Apex トリガー入門 | 完了 |
| 一括 Apex トリガー | 完了（「Apex トリガー」モジュール終了） |
| Triggers and Order of Execution（実行順序） | 説明を最後まで読んだ |
| Apex 単体テストを始める | テストを 3 つ書いた。Challenge の結果は未確認 |

## まだむずかしいところ（復習する）

- 関連レコードを作るトリガー（AddRelatedRecord）
- 一括処理化を、書くときに考えること
- `insert` と `update` のどちらを使うか
- 子リレーション名

## 今日まちがえたところ

| まちがい | 正しい形 |
|---|---|
| 「更新の前」なのに `before insert` | `before update` |
| `before upsert` | `before update`（upsert はイベントにない） |
| `Trigger.new` と `Trigger.old` が逆 | old = 変わる前、new = 新しい |
| `if (!a.Phone)` | `if (a.Phone == null)` |
| `Match_Billing_Address` | `Match_Billing_Address__c` |
| `if` で郵便番号をくらべた | 問題文の「条件」はチェックボックスが true |
| `new Todo()`、`new List<Task>` | `new List<Task>()` |
| Closed Won の `if` を書き忘れた | 「条件」と「操作」を分けて読む |
| テストメソッドの `@IsTest` を忘れた | メソッドにもつける |
| 日付を `20260131` と書いた | `Date.newInstance(2026, 1, 31)` |

## 試験のツボ

- レコード自身の値を変える → before。ほかのレコードを作る → after
- `Trigger.new[0]` を見たら、まとめて来たときに困るコードと疑う
- `for` の中に SOQL や DML があったら、それがダメな理由
- 保存や削除をトリガーで止める → `addError()`
- before トリガー → 入力規則 → 保存 → after トリガー
- 同じイベントのトリガーが 2 つ → 順番は保証されない
- リリースに必要なコードカバー率は 75% 以上
- テストの SOQL が 0 件になる → 組織のデータが見えないから

## 1. Apex トリガー

レコードの挿入・更新・削除などの「前」か「後」に、自動で動くコード。レコードトリガーフローのコード版。

- コールしなくても、レコードを保存すると自動で動く
- コードを保存しただけで有効になる（フローのような「有効化」はいらない）
- 止めたいときは、Setup → Apex Triggers → Edit
- 値のチェックや項目の更新は、入力規則・フロー。ロジックが複雑すぎる、処理が重いときは Apex トリガー

```apex
trigger 名前 on オブジェクト (イベント, イベント) {
    // やること
}
```

### イベントは 7 つ

| | 前（before） | 後（after） |
|---|---|---|
| 挿入 | `before insert` | `after insert` |
| 更新 | `before update` | `after update` |
| 削除 | `before delete` | `after delete` |
| 復元 | なし | `after undelete` |

upsert はイベントにない。upsert すると、レコードごとに insert か update のトリガーが動く。

### before と after のちがい

Save を押す → before トリガー → データベースに保存されて Id がつく → after トリガー

| | 向いていること | 理由 |
|---|---|---|
| before | そのレコード自身の値を変える、チェックする | まだ保存前だから、値を入れるだけでいい |
| after | ほかのレコードを作る・変える | Id がもうあるから、つなげられる |

- before で自分の値を変えるとき、`insert` や `update` は書かない。書くとエラー
- after では、`Trigger.new` の値は変えられない（参照のみ）

### コンテキスト変数

トリガーの中で使える、Salesforce が用意してくれた変数。`Trigger.` で始まる。

| 変数 | 中身 |
|---|---|
| `Trigger.new` | 新しいレコードのリスト |
| `Trigger.old` | 変わる前（または削除された）レコードのリスト |
| `Trigger.oldMap` | `Trigger.old` のマップ版。キーが Id |
| `Trigger.isInsert` / `isUpdate` / `isDelete` / `isUndelete` | どのイベントで動いたか（true / false） |
| `Trigger.isBefore` / `isAfter` | 前か後か（true / false） |
| `Trigger.operationType` | 今のイベント。`switch` で分けるときに使う |

| イベント | `Trigger.new` | `Trigger.old` |
|---|---|---|
| insert | ある | ない |
| update | ある | ある |
| delete | ない | ある |
| undelete | ある | ない |

電話番号を 111 から 222 に変えたら、old は 111、new は 222。

`Trigger.new` は、1 件だけの保存でもリスト。だから `for` で 1 件ずつ見る。

```apex
for (Account a : Trigger.new) {
    a.Description = 'テスト';
}
```

### 条件（if）の書き方

| 書き方 | 意味 |
|---|---|
| `a.Phone == null` | 電話番号が空っぽなら |
| `a.Phone != null` | 電話番号が入っているなら |
| `a.チェックボックス == true` | チェックが入っているなら |
| `A && B` | A かつ B |
| `A \|\| B` | A または B |

- `=` は入れる、`==` はくらべる
- `if (!a.Phone)` は JavaScript の書き方。Apex の `if` には、true か false になるものしか入れられない

### クラスのメソッドをコールする

長い処理はクラスに書いて、トリガーは短くする。使い回せて、直しやすい。

```apex
CustomContactNotification.notifyUsers(recipientIDs, recordCount);
```

- 形は「クラス名.メソッド名(渡す値)」。同じ組織の中なので import はいらない
- `new` がいらないのは、メソッドが `static` だから
- ほかのクラスから使うには、`public`（または `global`）が必要

### addError()

保存や削除を止めて、画面にエラーを出すメソッド。`addError()` はエラーを出す側、`try-catch` は受け止める側。

```apex
Trigger.oldMap.get(a.Id).addError('Cannot delete account with related opportunities.');
```

### コールアウト

外部の Web サービスを呼び出すこと。トリガーからするときは、保存の処理が待たされないように、非同期（バックグラウンド）でする。

### 子リレーション名

親から子をたどるときに使う名前。覚えなくていい。必要なときに調べる。

- 標準オブジェクト：だいたい複数形（`Contacts`、`Opportunities`、`Cases`）
- カスタムオブジェクト：子リレーション名 + `__r`
- カスタムの調べ方：子のオブジェクト → 項目とリレーション → 親につながる項目 → 子リレーション名

## 2. 一括 Apex トリガー

一括処理化（bulkify）：何件まとめて来ても動くように書くこと。理由はガバナ制限。

| 使うもの | 1 回のトランザクションの上限 |
|---|---|
| SOQL | 100 回（同期）、200 回（非同期） |
| DML | 150 回 |

トリガーは、一度に 200 件ずつ動く。400 件なら 2 回に分かれる。

### トリガーの型：取ってくる → 見る → 保存する

```apex
trigger 名前 on オブジェクト (イベント) {
    // 1. 必要なら、SOQL でまとめて取ってくる
    // 2. for で 1 件ずつ見る。保存したいものはリストに add するだけ
    // 3. 最後に、リストをまとめて保存する
}
```

### やってはいけないこと

| ダメ | どうなる？ | 正しい形 |
|---|---|---|
| `Trigger.new[0]` | 1 件目しか処理しない。エラーも出ない | `for` で全部見る |
| `for` の中に `[SELECT ...]` | 件数の分だけ SOQL が動く | `for` の上に出す。`WHERE AccountId IN :Trigger.new` |
| `for` の中に `insert` / `update` | 件数の分だけ DML が動く | リストに `add` して、`for` の下で 1 回 |

書いたあとは、`for` の `{ }` の中だけ見て、SOQL と DML がないかチェックする。

### insert と update の見分け方

- `new` で新しく作ったもの → `insert`
- もうあるレコードを変えたもの → `update`

トリガーのイベントと、中で使う DML は、同じじゃなくていい。
商談の `after update` で動いても、新しい ToDo を作るなら `insert`。

### リストの作り方

```apex
List<Task> insertTodo = new List<Task>();
```

- 左と右が同じ `List<〇〇>` になる。最後の `()` を忘れない
- ToDo の API 参照名は `Task`

## 3. 実行順序（Order of Execution）

Save を押したあと、自動化が動く順番の決まり。

1. before のフロー（高速項目更新）
2. before トリガー
3. 入力規則
4. 重複ルール（ブロックなら、ここで終わり）
5. データベースに保存（まだ仮）
6. after トリガー
7. after のフロー（アクションと関連レコード）
8. コミット（本当に確定）

- before トリガーで値を入れれば、そのあとの入力規則に通る
- メールの送信は、コミットのあと
- 同じイベントのトリガーが 2 つあると、どっちが先に動くかは保証されない
- ワークフロールールが項目を変えると、before update と after update のトリガーがもう 1 回だけ動く
- 積み上げ集計項目があると、親も保存の流れに入る。親のトリガーも動く

## 4. Apex 単体テスト

コードが思ったとおりに動くかを、コードで確かめること。形は「動かす → 確かめる」。

```apex
@IsTest
private class TaskUtilTest {
    @IsTest
    static void testTaskHighPriority() {
        String pri = TaskUtil.getTaskPriority('CA');   // 動かす
        Assert.areEqual('High', pri);                  // 確かめる
    }
}
```

### @IsTest（アノテーション）

- クラスにつける：このクラスはテスト用
- メソッドにつける：このメソッドをテストとして実行する

両方に必要。メソッドにつけ忘れると、テストとして動かない。エラーも出ない。

### Assert（アサート）

| 書き方 | 何を確かめる？ |
|---|---|
| `Assert.areEqual(期待する値, 実際の値)` | 同じか |
| `Assert.isNull(値)` | 空っぽか |
| `System.assertEquals(期待する値, 実際の値)` | 昔の書き方。意味は `areEqual` と同じ |

- 期待する値が先
- Assert がないと、合格しても「答えが正しいか」は確かめられていない

### 失敗したとき

| エラー | 意味 |
|---|---|
| `AssertException` | 答えがちがった。Expected が期待した値、Actual が実際の値 |
| `NullPointerException` | 空っぽ（null）を使おうとして、コードが止まった |

### コードカバー率

テストで実際に動いた行の割合。

- 本番にリリースするには、組織全体で **75% 以上**と、テストの全部合格が必要
- トリガーは、1 つ 1 つに何かしらのテストが必要
- `if` があるコードは、それぞれの道を通るテストを書かないと 100% にならない
- 正常な値だけじゃなくて、変な値（異常）もテストする

### テストデータなどの決まり

- `private` のメソッドはテストから直接コールできない。`public` のメソッドをコールして、中で動かしてもらう
- テストで作ったレコードは、終わるとロールバックされる
- 組織のデータは見えない。テストの中で自分で作る（User や Profile などは見える）
- `@IsTest(SeeAllData=true)` で見えるけど、おすすめされない
- メールは送られない
- コールアウトはできない（疑似コールアウトを使う）
- SOSL の結果は空っぽ（`Test.setFixedSearchResults()` で決めておく）
- テストスイート：いくつかのテストクラスを、まとめて動かすためのセット

### 開発者コンソールの使い方

- Run Test は、今開いているタブのクラスを動かす。押す前にタブの名前を見る
- Problems に赤い数字があるときは、保存できていない
- カバー率は、テストされる側のクラスを開いて、左上の Code Coverage → All Tests

## Challenge で書いたコード

ほかに、練習用の `HelloWorldTrigger` と、`TemperatureConverterTest` のテストメソッド 1 つを書いた。

### AccountAddressTrigger

チェックが入っていたら、納入先の郵便番号に、請求先の郵便番号を入れる。
before なのは、取引先自身の値を変えるだけだから。

```apex
trigger AccountAddressTrigger on Account (before insert, before update) {
    for (Account a : Trigger.new) {
        if (a.Match_Billing_Address__c == true) {
            a.ShippingPostalCode = a.BillingPostalCode;
        }
    }
}
```

### ClosedOpportunityTrigger

商談が Closed Won なら、フォローアップの ToDo を作る。
after なのは、商談の Id を使って ToDo をつなぐから。`WhatId` は、ToDo をどのレコードにつなぐかを入れる項目。

```apex
trigger ClosedOpportunityTrigger on Opportunity (after insert, after update) {
    List<Task> insertTodo = new List<Task>();
    for (Opportunity o : Trigger.new) {
        if (o.StageName == 'Closed Won') {
            insertTodo.add(new Task(Subject = 'Follow Up Test Task', WhatId = o.Id));
        }
    }
    insert insertTodo;
}
```

### TestVerifyDate

日付のクラスを、3 つの道すべて通してテストする。

```apex
@IsTest
public class TestVerifyDate {
    @IsTest
    static void testWith30Days() {
        Date date1 = Date.newInstance(2026, 1, 1);
        Date date2 = Date.newInstance(2026, 1, 11);
        Date result = VerifyDate.CheckDates(date1, date2);
        Assert.areEqual(date2, result);
    }
    @IsTest
    static void testBeforeDate1() {
        Date date1 = Date.newInstance(2026, 1, 2);
        Date date2 = Date.newInstance(2026, 1, 1);
        Date result = VerifyDate.CheckDates(date1, date2);
        Assert.areEqual(Date.newInstance(2026, 1, 31), result);
    }
    @IsTest
    static void testOverDate() {
        Date date1 = Date.newInstance(2026, 1, 2);
        Date date2 = Date.newInstance(2026, 3, 1);
        Date result = VerifyDate.CheckDates(date1, date2);
        Assert.areEqual(Date.newInstance(2026, 1, 31), result);
    }
}
```

## 次にやること

1. 「Apex 単体テストを始める」の Challenge が通ったか確認する
2. 次の単元「Apex トリガーをテストする」
3. 「Apex テストのテストデータを作成する」
4. 「Apex テスト」が終わったら「非同期 Apex」
5. やり残し：トリガーの小さな練習問題 5〜9
