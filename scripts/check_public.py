#!/usr/bin/env python3
"""公開してはいけない内容が混ざっていないか調べるスクリプト。

使い方（リポジトリのルートで）:
    python3 scripts/check_public.py            管理対象と未追加のファイルを全部調べる
    python3 scripts/check_public.py --staged   これからコミットする内容だけ調べる

見つかったら終了コード 1 を返します。値そのものは表示しません（ログも公開されるため）。
自分だけの禁止ワード（会社名・本名・住所など）は .private-words.txt に1行1語で書きます。
このファイルは .gitignore 済みで、GitHub には上がりません。

機械で見つかるのは決まった形のものだけです。仕事の内部の話や教材の丸写しは、
自分で読んで確認してください。
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS_FILE = ROOT / ".private-words.txt"

RULES = [
    ("秘密鍵", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("APIキー・トークン", re.compile(
        r"\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
        r"|(?:AKIA|ASIA)[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[abprs]-[A-Za-z0-9-]{10,}"
        r"|[sr]k_live_[A-Za-z0-9]{16,})")),
    ("パスワードなどの値", re.compile(
        r"(?i)(?:password|passwd|secret|api[_-]?key|access[_-]?token|パスワード)[\"']?\s*[:=：]\s*"
        r"[\"']?(?!your|example|xxx|dummy|changeme|process\.|os\.|env)[A-Za-z0-9_\-+/@!#$%^&*.]{8,}")),
    ("パスワード入りのURL", re.compile(r"\b[a-z][a-z0-9+]*://[^\s/:@<>]+:[^\s/@<>]+@")),
    ("メールアドレス", re.compile(
        r"\b[A-Za-z0-9._%+-]+@(?!example\.|users\.noreply\.github\.com)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")),
    ("電話番号", re.compile(r"(?<![\d-])0\d{1,4}-\d{1,4}-\d{3,4}(?![\d-])|(?<!\d)0[789]0\d{8}(?!\d)")),
    ("郵便番号", re.compile(r"〒\s*\d{3}-?\d{4}")),
]


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout


def main() -> int:
    staged = "--staged" in sys.argv[1:]
    if staged:
        raw = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    else:
        raw = git("ls-files", "--cached", "--others", "--exclude-standard", "-z")
    names = [n for n in raw.decode("utf-8").split("\0") if n]

    rules = list(RULES)
    if WORDS_FILE.exists():
        for word in WORDS_FILE.read_text(encoding="utf-8").splitlines():
            word = word.strip()
            if word and not word.startswith("#"):
                rules.append(("自分の禁止ワード", re.compile(re.escape(word), re.I)))

    found = []
    for name in names:
        base = name.rsplit("/", 1)[-1]
        if (base == ".env" or base.startswith(".env.")) and base != ".env.example" or base == WORDS_FILE.name:
            found.append(f"{name}: このファイルは公開できません")
            continue
        if staged:
            data = git("show", f":{name}")
        elif (ROOT / name).is_file():
            data = (ROOT / name).read_bytes()
        else:
            continue
        if b"\0" in data:
            continue
        for number, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
            for label in dict.fromkeys(label for label, rule in rules if rule.search(line)):
                found.append(f"{name}:{number} {label}らしきもの")

    if found:
        print("公開しないほうがいい内容が見つかりました:", file=sys.stderr)
        for item in found:
            print(f"  - {item}", file=sys.stderr)
        return 1
    print(f"公開チェックOK（{len(names)} ファイル）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
