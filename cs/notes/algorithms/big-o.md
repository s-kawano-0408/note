# Big-O 記法（漸近記法）

- 日付: 2026-12-12
- 分野: algorithms

> これは見本のノートです。書き方の参考にしたら、自分の言葉で書き直してください。

## 要点

- 入力サイズ n が大きくなったときに、処理時間（やメモリ）がどう増えるかを表す
- 定数倍と低次の項は無視する（3n² + 5n + 2 は O(n²)）
- よく出る順：O(1) < O(log n) < O(n) < O(n log n) < O(n²) < O(2ⁿ)
- 特に断りがなければ「最悪の場合」の上限を指すことが多い

## 自分の言葉での説明

「データが10倍になったら、時間は何倍になるか」の目安。
O(n) なら10倍、O(n²) なら100倍、O(log n) ならほんの少ししか増えない。
細かい速さではなく、データが増えたときの「伸び方の形」を比べるための道具。

## コード例

```python
def contains(items, target):  # O(n): 最悪すべての要素を見る
    for x in items:
        if x == target:
            return True
    return False


def has_duplicate(items):  # O(n²): 全ペアを比べる
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j]:
                return True
    return False


def has_duplicate_fast(items):  # O(n): set を使うと1回の走査で済む
    seen = set()
    for x in items:
        if x in seen:
            return True
        seen.add(x)
    return False
```

## 参考資料

- [ハーバード CS50 - 漸近記法 (動画)](https://www.youtube.com/watch?v=iOq5kSKqeR4)
- [Big-O Cheat Sheet](http://bigocheatsheet.com/)
