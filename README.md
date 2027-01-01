# note

学習記録用のリポジトリです。次の3種類の学びをまとめています。

| セクション | 内容 |
| --- | --- |
| 📝 [TIL](til/README.md) | 個人開発で学んだこと（Today I Learned）。テーマ別に1件1ファイル |
| 📚 [CS基礎](cs/README.md) | [coding-interview-university](https://github.com/jwasham/coding-interview-university) 日本語版のチェックリストと、項目ごとの自分のノート |
| 📡 [テックレーダー](radar/README.md) | 最新技術を試した感想を Adopt / Trial / Assess / Hold で評価。[レーダー図](https://s-kawano-0408.github.io/note/) |

## いまの状況

<!-- この表と「最新の記録」は scripts/build.py が自動生成します。目印のコメントの間は手で編集しないでください。 -->
<!-- stats:start -->
| セクション | いまの状況 |
| --- | --- |
| [TIL](til/README.md) | **9** 件（1 テーマ） |
| [CS基礎](cs/README.md) | `░░░░░░░░░░░░░░░░░░░░` **0 / 460** 項目（0%）・ノート 0 件 |
| [テックレーダー](radar/README.md) | **0** 技術（Adopt 0 / Trial 0 / Assess 0 / Hold 0） |
<!-- stats:end -->

## 最新の記録

<!-- recent:start -->
- 2027-01-01 [TIL] [Platform デベロッパー 学習メモ：承認プロセス・検索・レコードトリガーフロー](til/salesforce/platform-developer-approval-search-and-record-triggered-flow.md)
- 2026-12-31 [TIL] [Platform デベロッパー 学習メモ：データモデリング・数式と入力規則・データ管理](til/salesforce/platform-developer-data-modeling-and-data-management.md)
- 2026-12-27 [TIL] [Platform デベロッパー 学習メモ：トリガーのテストとテストデータ](til/salesforce/platform-developer-apex-trigger-tests-and-test-data.md)
- 2026-12-25 [TIL] [Agentblazer Champion 2026 学習メモ：AI のデータとプロンプトの基本](til/salesforce/agentblazer-champion-data-and-prompts.md)
- 2026-12-24 [TIL] [Platform デベロッパー 学習メモ：Apex トリガーと単体テスト](til/salesforce/platform-developer-apex-triggers-and-tests.md)
<!-- recent:end -->

---

## 新しい記録を追加する手順

どの記録も「**テンプレートをコピー → 中身を書く → push**」の3ステップです。
push すると GitHub Actions が自動で目次・この README・レーダー図を更新します（1〜2分かかります）。

> [!TIP]
> **GitHub のサイト上だけでも追加できます。**
> リポジトリのページで目的のフォルダを開き、「Add file」→「Create new file」を押します。
> ファイル名の欄に `git/amend-last-commit-message.md` のように `/` を入れると、フォルダも一緒に作られます。
> テンプレートの中身を貼り付けて書き、「Commit changes」を押せば完了です。

以下は、自分のパソコンで作業する場合の手順です。

### TILを追加する

1. テーマ（フォルダ名）と、内容がわかるファイル名を決めます。どちらも **英小文字・数字・ハイフン** だけにします
   - 例：`til/docker/reduce-image-size.md`
2. テンプレートをコピーします

   ```sh
   mkdir -p til/docker
   cp templates/til.md til/docker/reduce-image-size.md
   ```

3. ファイルを開き、`# タイトル`、`- 日付: 2026-12-12`、`- プロジェクト: ○○` と本文を書きます
4. push します

   ```sh
   git add .
   git commit -m "TIL: Dockerイメージを小さくする"
   git push
   ```

### CS基礎を進める

1. 終わった項目は、[cs/README.md](cs/README.md) の `- [ ]` を `- [x]` に書き換えます
2. ノートを書くときは、テンプレートをコピーします（`<分野>` と `<項目>` は英小文字・ハイフン）

   ```sh
   mkdir -p cs/notes/data-structures
   cp templates/cs-note.md cs/notes/data-structures/linked-list.md
   ```

3. ノートに「要点 / 自分の言葉での説明 / コード例 / 参考資料」を書きます
4. [cs/README.md](cs/README.md) の該当項目の行の末尾に、ノートへのリンクを追記します

   ```markdown
   - [ ] [連結リスト (動画)](https://...) — 📝 [ノート](notes/data-structures/linked-list.md)
   ```

5. `git add .` → `git commit -m "CS: 連結リスト"` → `git push`

### テックレーダーに技術を追加する

1. テンプレートをコピーします（ファイル名は技術名を英小文字・ハイフンにしたもの）

   ```sh
   cp templates/radar-entry.md radar/entries/astro.md
   ```

2. 先頭のメタ情報（`---` で囲まれた部分）を書きます

   | 項目 | 書くこと |
   | --- | --- |
   | `name` | 図に表示する名前（例：`Astro`） |
   | `quadrant` | `Languages & Frameworks` / `Tools` / `Platforms` / `Techniques` のどれか |
   | `ring` | `Adopt` / `Trial` / `Assess` / `Hold` のどれか |
   | `tried` | 試した日（`2026-12-12` の形） |
   | `previous_ring` | 初めて載せるときは `new` |

3. 本文に「試したこと / 良かった点 / いまいちだった点 / 結論」を書きます
4. `git add .` → `git commit -m "Radar: Astro"` → `git push`

### テックレーダーの評価を変える

1. メタ情報の `ring` を新しい輪に、`previous_ring` を **前の輪** に、`tried` を今日の日付に書き換えます
   - 図では内側へ動いたら ▲、外側へ動いたら ▼ が付きます
2. ファイル末尾の「評価の履歴」の表に、日付・新しい輪・理由を1行追記します
3. 次に見直して変化がなかったときは、`previous_ring` を空欄にします（● 表示に戻ります）

### 公開前のチェック

このリポジトリは誰でも見られるので、コミット前に危ない内容を自動で調べます。
自分のパソコンでは、最初に1回だけ次を実行してください。

```sh
git config core.hooksPath .githooks
```

- APIキー・パスワード・メールアドレス・電話番号などが見つかると、コミットが止まります
- 会社名や本名なども止めたいときは、`.private-words.txt` に1行1語で書きます（GitHub には上がりません）
- まだ公開したくない下書きは `drafts/` に置きます（GitHub には上がりません）
- GitHub のサイト上で直接書いた場合は、**公開された後**のチェックになります
- 仕事の内部の話や教材の丸写しは自動では見つからないので、自分で確認してください

### うまくいかないとき

- GitHub の「Actions」タブで、失敗した実行（赤い ×）を開くと理由が日本語で表示されます
  （例：「ring は Adopt / Trial / Assess / Hold のどれかにしてください」）
- 自分のパソコンで確認したいときは、`python3 scripts/build.py` を実行します（追加のインストールは不要）
- 自動更新のコミットが入るので、次に作業する前に `git pull` してください

## フォルダ構成

```
note/
├── README.md          このページ（集計部分は自動生成）
├── til/               TIL（til/<テーマ>/<内容>.md）
├── cs/                CS基礎（README.md がチェックリスト、notes/ が自分のノート）
├── radar/             テックレーダー（entries/ が感想、site/ が公開ページ）
├── templates/         3種類のテンプレート
├── scripts/build.py   目次・集計・レーダーのデータを生成するスクリプト
└── .github/workflows/ push のたびに build.py を実行し、GitHub Pages に公開する設定
```

## ライセンス・出典

- [cs/README.md](cs/README.md) は [jwasham/coding-interview-university](https://github.com/jwasham/coding-interview-university)（John Washam 氏とコントリビューター）の日本語版をもとにしたもので、
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.ja) で提供されます（詳細は同ファイル冒頭）
- レーダー図は [zalando/tech-radar](https://github.com/zalando/tech-radar)（MIT License）を CDN から読み込んで使っています
- TIL の形は [simonw/til](https://github.com/simonw/til) を参考にしています
