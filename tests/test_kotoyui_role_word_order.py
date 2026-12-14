"""語順の読み出しの形のテスト（解析は通さず、文ごとの語の並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_role_word_order_run as WO  # noqa: E402

Q = [(1, "どこ", "PRON", 3, "obl", "どこ"), (2, "に", "ADP", 1, "case", "に"), (3, "置く", "VERB", 0, "ROOT", "置き")]


def place(num):
    head = [(1, "x", "NOUN", 3, "nsubj", "x"), (2, "は", "ADP", 1, "case", "は")]
    tail = [(5, "場所y", "NOUN", 7, "obl", "場所y"), (6, "に", "ADP", 5, "case", "に"), (7, "置く", "VERB", 0, "ROOT", "置き")]
    if num:
        return head + [(3, num, "NUM", 5, "compound", num), (4, "番", "NOUN", 5, "compound", "番")] + tail
    return head + tail


def fake(text):
    if text.startswith("どこ"):
        return Q
    if text.startswith("3番"):
        return place(None)
    if "3番" in text:
        return place("3")
    if "7番" in text:
        return place("7")
    return place(None)


def test_cases_are_independent_copies_and_number_kept_reaches_f1():
    res = WO.run(dict(物="x", 場所B="場所y"), fake)
    assert list(res["場合"]) == ["学習なし", "元の学習", "新しい語順の学習"]
    f1 = {c: v["評価"][0] for c, v in res["場合"].items()}
    assert f1["学習なし"]["未学習"] and f1["元の学習"]["未学習"]
    assert f1["新しい語順の学習"]["形"] == dict(時=[], 場所=[1])
    assert res["場合"]["元の学習"]["確認"][0]["単位"] == ["場所B", "False"]  # 実際の語は伏せ語に直る
