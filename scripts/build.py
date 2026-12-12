#!/usr/bin/env python3
"""目次・README の集計・レーダー図のデータを自動生成するスクリプト。

使い方（リポジトリのルートで）:
    python3 scripts/build.py

生成・更新するファイル:
    til/README.md          TIL の目次（テーマ別・日付付き）と件数
    README.md              「いまの状況」「最新の記録」の部分（マーカーの間だけ）
    radar/site/entries.js  レーダー図に載せる技術の一覧

標準ライブラリだけで動きます（追加のインストールは不要）。
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "s-kawano-0408/note")
BRANCH = "main"
BLOB_URL = f"https://github.com/{REPO}/blob/{BRANCH}"

# zalando/tech-radar の quadrant 番号: 0=右下, 1=左下, 2=左上, 3=右上
# （Thoughtworks のレーダーと同じ配置にする）
QUADRANTS = ["Languages & Frameworks", "Platforms", "Techniques", "Tools"]
RINGS = ["Adopt", "Trial", "Assess", "Hold"]

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

errors: list[str] = []


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_if_changed(path: Path, content: str) -> None:
    if path.exists() and read(path) == content:
        return
    path.write_text(content, encoding="utf-8")
    print(f"更新: {rel(path)}")


def parse_heading_doc(path: Path) -> dict:
    """先頭の「# タイトル」と「- 日付: YYYY-MM-DD」などの行を読む。"""
    text = read(path)
    info = {"path": path, "title": None, "date": None, "project": None}
    for line in text.splitlines():
        s = line.strip()
        if info["title"] is None and s.startswith("# "):
            info["title"] = s[2:].strip()
            continue
        m = re.match(r"^-\s*(日付|プロジェクト)\s*[:：]\s*(.*)$", s)
        if m:
            key = "date" if m.group(1) == "日付" else "project"
            if info[key] is None:
                info[key] = m.group(2).strip()
        if s.startswith("## "):  # 本文に入ったら終わり
            break
    if not info["title"]:
        errors.append(f"{rel(path)}: 先頭に「# タイトル」がありません")
    if not info["date"] or not DATE_RE.match(info["date"]):
        errors.append(f"{rel(path)}: 「- 日付: YYYY-MM-DD」の行が見つからないか、形式が違います")
        info["date"] = info["date"] or "0000-00-00"
    return info


def parse_front_matter(path: Path) -> dict:
    """ファイル先頭の --- で囲まれた「キー: 値」を読む（# 以降はコメント）。"""
    lines = read(path).splitlines()
    meta: dict = {}
    if not lines or lines[0].strip() != "---":
        errors.append(f"{rel(path)}: 先頭に --- で囲まれたメタ情報がありません")
        return meta
    for line in lines[1:]:
        if line.strip() == "---":
            return meta
        line = re.sub(r"\s+#.*$", "", line).strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip().strip('"').strip("'")
    errors.append(f"{rel(path)}: メタ情報の終わりの --- がありません")
    return meta


# ---------------------------------------------------------------- TIL

def collect_til() -> list[dict]:
    items = []
    for path in sorted((ROOT / "til").glob("*/*.md")):
        topic = path.parent.name
        if not SLUG_RE.match(path.stem) or not SLUG_RE.match(topic):
            errors.append(f"{rel(path)}: フォルダ名・ファイル名は英小文字・数字・ハイフンだけにしてください")
        info = parse_heading_doc(path)
        info["topic"] = topic
        items.append(info)
    return items


def build_til_readme(items: list[dict]) -> None:
    out = [
        "# TIL（Today I Learned）",
        "",
        "<!-- このファイルは scripts/build.py が自動生成します。手で編集しないでください。 -->",
        "",
        f"個人開発で学んだことの記録です。合計 **{len(items)}** 件。",
        "",
        "書き方は [templates/til.md](../templates/til.md) と [ルートの README](../README.md#tilを追加する) を参照してください。",
    ]
    topics = sorted({i["topic"] for i in items})
    for topic in topics:
        entries = sorted(
            (i for i in items if i["topic"] == topic),
            key=lambda i: (i["date"], i["title"] or ""),
            reverse=True,
        )
        out += ["", f"## {topic}（{len(entries)}）", ""]
        for i in entries:
            project = f"（{i['project']}）" if i["project"] and i["project"] != "なし" else ""
            out.append(f"- [{i['title']}]({topic}/{i['path'].name}) - {i['date']}{project}")
    write_if_changed(ROOT / "til" / "README.md", "\n".join(out) + "\n")


# ---------------------------------------------------------------- CS

def collect_cs() -> tuple[int, int, list[dict]]:
    text = read(ROOT / "cs" / "README.md")
    boxes = re.findall(r"^\s*- \[([ xX])\]", text, flags=re.M)
    done = sum(1 for b in boxes if b.lower() == "x")
    notes = []
    for path in sorted((ROOT / "cs" / "notes").glob("*/*.md")):
        info = parse_heading_doc(path)
        link = f"notes/{path.parent.name}/{path.name}"
        if link not in text:
            print(f"注意: {rel(path)} へのリンクが cs/README.md にありません", file=sys.stderr)
        notes.append(info)
    return done, len(boxes), notes


# ---------------------------------------------------------------- Radar

def collect_radar() -> list[dict]:
    items = []
    for path in sorted((ROOT / "radar" / "entries").glob("*.md")):
        meta = parse_front_matter(path)
        name = meta.get("name") or path.stem
        quadrant = meta.get("quadrant", "")
        ring = meta.get("ring", "")
        tried = meta.get("tried", "")
        prev = meta.get("previous_ring", "")
        ok = True
        if quadrant not in QUADRANTS:
            errors.append(f"{rel(path)}: quadrant は {' / '.join(QUADRANTS)} のどれかにしてください（今: {quadrant!r}）")
            ok = False
        if ring not in RINGS:
            errors.append(f"{rel(path)}: ring は {' / '.join(RINGS)} のどれかにしてください（今: {ring!r}）")
            ok = False
        if not DATE_RE.match(tried):
            errors.append(f"{rel(path)}: tried は YYYY-MM-DD の形にしてください（今: {tried!r}）")
            tried = "0000-00-00"
        if prev and prev != "new" and prev not in RINGS:
            errors.append(f"{rel(path)}: previous_ring は new / {' / '.join(RINGS)} / 空欄 のどれかにしてください（今: {prev!r}）")
            ok = False
        if not ok:
            continue
        if prev == "new":
            moved = 2
        elif prev and RINGS.index(prev) != RINGS.index(ring):
            # 内側（Adopt 側）へ動いたら 1、外側へ動いたら -1
            moved = 1 if RINGS.index(ring) < RINGS.index(prev) else -1
        else:
            moved = 0
        items.append({
            "path": path, "title": name, "date": tried, "ring": ring, "quadrant": quadrant,
            "entry": {
                "label": name,
                "quadrant": QUADRANTS.index(quadrant),
                "ring": RINGS.index(ring),
                "moved": moved,
                "link": f"{BLOB_URL}/{rel(path)}",
                "active": True,
            },
        })
    return items


def build_radar_data(items: list[dict]) -> None:
    entries = [i["entry"] for i in sorted(items, key=lambda i: i["title"].lower())]
    date = max((i["date"] for i in items), default="")
    content = (
        "// このファイルは scripts/build.py が自動生成します。手で編集しないでください。\n"
        f"window.RADAR_REPO_URL = {json.dumps(f'https://github.com/{REPO}')};\n"
        f"window.RADAR_DATE = {json.dumps(date)};\n"
        f"window.RADAR_ENTRIES = {json.dumps(entries, ensure_ascii=False, indent=2)};\n"
    )
    write_if_changed(ROOT / "radar" / "site" / "entries.js", content)


# ---------------------------------------------------------------- README

def replace_block(text: str, name: str, body: str) -> str:
    pattern = re.compile(
        rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", flags=re.S
    )
    if not pattern.search(text):
        errors.append(f"README.md: <!-- {name}:start --> と <!-- {name}:end --> の目印が見つかりません")
        return text
    return pattern.sub(lambda m: m.group(1) + body + m.group(2), text)


def build_root_readme(til, cs_done, cs_total, cs_notes, radar) -> None:
    pct = (cs_done * 100 // cs_total) if cs_total else 0
    bar_len = 20
    filled = (cs_done * bar_len // cs_total) if cs_total else 0
    bar = "█" * filled + "░" * (bar_len - filled)
    ring_counts = " / ".join(f"{r} {sum(1 for i in radar if i['ring'] == r)}" for r in RINGS)
    stats = "\n".join([
        "| セクション | いまの状況 |",
        "| --- | --- |",
        f"| [TIL](til/README.md) | **{len(til)}** 件（{len({i['topic'] for i in til})} テーマ） |",
        f"| [CS基礎](cs/README.md) | `{bar}` **{cs_done} / {cs_total}** 項目（{pct}%）・ノート {len(cs_notes)} 件 |",
        f"| [テックレーダー](radar/README.md) | **{len(radar)}** 技術（{ring_counts}） |",
        "",
    ])

    recent = (
        [("TIL", i) for i in til]
        + [("CS", i) for i in cs_notes]
        + [("Radar", i) for i in radar]
    )
    recent.sort(key=lambda x: (x[1]["date"], x[1]["title"] or ""), reverse=True)
    lines = []
    for section, i in recent[:5]:
        title = i["title"]
        if section == "Radar":
            title = f"{title}（{i['ring']}）"
        lines.append(f"- {i['date']} [{section}] [{title}]({rel(i['path'])})")
    recent_md = "\n".join(lines or ["- まだ記録がありません"]) + "\n"

    path = ROOT / "README.md"
    text = read(path)
    text = replace_block(text, "stats", stats)
    text = replace_block(text, "recent", recent_md)
    write_if_changed(path, text)


def main() -> int:
    til = collect_til()
    cs_done, cs_total, cs_notes = collect_cs()
    radar = collect_radar()
    if errors:
        print("エラーがあるため生成を中止しました:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    build_til_readme(til)
    build_radar_data(radar)
    build_root_readme(til, cs_done, cs_total, cs_notes, radar)
    print(f"完了: TIL {len(til)} 件 / CS {cs_done}/{cs_total} / レーダー {len(radar)} 技術")
    return 0


if __name__ == "__main__":
    sys.exit(main())
