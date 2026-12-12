# テックレーダー

最新技術を試した感想を、[Thoughtworks Technology Radar](https://www.thoughtworks.com/radar) の考え方で記録しています。

📡 **レーダー図: https://s-kawano-0408.github.io/note/**

## 輪（評価）

| 輪 | 意味 |
| --- | --- |
| **Adopt** | 使う。自信を持っておすすめできる |
| **Trial** | 試験的に使う。小さなプロジェクトで使ってみる価値がある |
| **Assess** | 評価中。調べたり触ったりしている段階 |
| **Hold** | 使わない・様子見 |

## 区分

Languages & Frameworks / Tools / Platforms / Techniques の4つ。

## 図の記号

| 記号 | 意味 | メタ情報の `previous_ring` |
| --- | --- | --- |
| ★ | 新しく載った | `new` |
| ▲ | 内側（Adopt 側）へ移動した | 前の輪（例：今 Trial で、前が Assess） |
| ▼ | 外側（Hold 側）へ移動した | 前の輪（例：今 Hold で、前が Trial） |
| ● | 変化なし | 空欄 |

## ファイル

- `entries/<技術名>.md` … 1技術1ファイルの感想。先頭のメタ情報（`---` で囲まれた部分）から図が作られます
- `site/` … GitHub Pages で公開するページ。`site/entries.js` は `scripts/build.py` が自動生成します

追加の手順は [ルートの README](../README.md#テックレーダーに技術を追加する) を参照してください。

## 技術一覧

一覧は [entries/](entries/) フォルダを見てください。
