"""I49zzzzz P0-B の続き（掲示板 #314・#316: 候補から掛かる先の節の頭を引く外側の診断）の確かめ。

文はリポジトリに無いので、手で書いた小さい語の並び（GiNZA の形）で仕組みを確かめる。
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b26 as B  # noqa: E402

# 甲は青い桶を背負い、赤い桶を戻した。 （番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形）
TOKS = [(1, "甲", "NOUN", 6, "nsubj", "甲"), (2, "は", "ADP", 1, "case", "は"), (3, "青い", "ADJ", 4, "acl", "青い"), (4, "桶", "NOUN", 6, "obj", "桶"),
        (5, "を", "ADP", 4, "case", "を"), (6, "背負う", "VERB", 11, "advcl", "背負い"), (7, "、", "PUNCT", 6, "punct", "、"),
        (8, "赤い", "ADJ", 9, "acl", "赤い"), (9, "桶", "NOUN", 11, "obj", "桶"), (10, "を", "ADP", 9, "case", "を"), (11, "戻す", "VERB", 0, "root", "戻し"),
        (12, "た", "AUX", 11, "aux", "た"), (13, "。", "PUNCT", 11, "punct", "。")]


def test_query_reaches_clause_head():
    assert B.query(TOKS, "青い桶")["見出し語"] == "背負う"
    assert B.query(TOKS, "赤い桶")["見出し語"] == "戻す"
    assert B.query(TOKS, "黒い籠")["対象が見つかった"] is False


def test_read_out_rule():
    per = {"青": dict(見出し語="背負う"), "赤": dict(見出し語="戻す")}
    assert B.read_out(per, "背負う") == "青"
    assert B.read_out(per, "運ぶ") == B.HOLD
    assert B.read_out({"青": dict(見出し語="背負う"), "赤": dict(見出し語="背負う")}, "背負う") == B.HOLD


def test_measure_counts():
    m = B.measure({"s1": TOKS}, {"青": "青い桶", "赤": "赤い桶"}, "背負う", {"s1": "青"})
    assert m["合った数"] == 1 and m["保留の数"] == 0


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_候補から掛かる先の節の頭を引く（#314・#316）"]["結果"]
    assert N["合った数"] == 2 and N["保留の数"] == 2
    for s in ("S1", "S2"):
        assert N["文"][s]["外側の読み取り"] == B.HOLD
        assert {q["節の頭"] for q in N["文"][s]["照会"].values()} == {"もう一方の述語"}
    assert N["文"]["S3"]["外側の読み取り"] == "候補甲" and N["文"]["S4"]["外側の読み取り"] == "候補乙"
    assert all(q["述語に着いた"] for v in N["文"].values() for q in v["照会"].values())
