"""I49zzzt 段 2: 本を読む・問いを作る・平らな検索（作り物の本で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzt_books as B  # noqa: E402

THINGS = ["学校", "裏山", "友達", "散歩", "図書館", "台所", "汽車", "灯台", "朝顔", "手紙", "音楽", "雨傘"]
ACTS = ["カラス", "ランプ", "ボート", "ピアノ", "ノート", "コップ"]


def _book(k, chapters=5, per=8):
    head = "題\n著者\n\n-------------------------------------------------------\n【記号について】\n-------------------------------------------------------\n"
    body = "前書きの文《ぶん》をここに置く。\n"
    for c in range(chapters):
        body += f"［＃３字下げ］第{c}章［＃「第{c}章」は中見出し］\n"
        for i in range(per):
            a, b, t = THINGS[(k * 5 + c * 3 + i) % len(THINGS)], THINGS[(k + c + i * 7) % len(THINGS)], ACTS[(k + c * 2 + i) % len(ACTS)]
            body += f"　{a}《よみ》の{t}を見て、{b}へ{k}{c}{i}番の道を歩いた。｜それ［＃「それ」に傍点］は遠かった！\n"
    return head + body + "\n底本：どこかの本\n"


def test_parse_keeps_chapters_and_strips_marks():
    ch = B.parse_book(_book(1))
    assert [c[0] for c in ch] == ["（前書き）"] + [f"第{c}章" for c in range(5)]
    assert ch[0][1] == ["前書きの文をここに置く。"] and len(ch[1][1]) == 16
    assert all("《" not in ln and "［" not in ln and "｜" not in ln for c in ch for ln in c[1])
    assert "底本" not in "".join(ln for c in ch for ln in c[1]) and "記号について" not in "".join(ln for c in ch for ln in c[1])


def test_pick_is_deterministic_and_distinct():
    names = [f"{i:06d}" for i in range(40)]
    a = B.pick_books(names, 5)
    assert a == B.pick_books(list(reversed(names)), 5) and len(set(a)) == 5


def _rows(n_books=3):
    return B.flatten({f"{k:06d}": B.parse_book(_book(k)) for k in range(n_books)})


def test_queries_have_exact_truth_sets():
    rows = _rows()
    qs = B.make_queries(rows, 30)
    assert len(qs) == 30 and {q["語の数"] for q in qs} == {1, 2}
    for q in qs:
        assert q["元の行"] in q["正解"]
        assert q["正解"] == {i for i, r in enumerate(rows) if all(w in B.words_of(r[3]) for w in q["問い"])}


def test_flat_search_finds_lines():
    rows = _rows()
    qs = B.make_queries(rows, 30)
    c = B.evaluate(B.FlatCounts(rows), rows, qs)
    w = B.evaluate(B.FlatWaves(rows, 1024), rows, qs)
    assert c["全体"]["問い"] == 30 and c["全体"]["十位以内"] >= 0.9 and w["全体"]["十位以内"] >= 0.7
    assert c["保存量"]["数"] > 0 and w["保存量"]["数"] == len(rows) * 1024
    assert len(B.without_book(rows, "000000")) == len(rows) - sum(r[0] == "000000" for r in rows)


def test_order_pairs_need_both_orders():
    rows = [("a", 0, 0, "学校から図書館へ歩いた。"), ("a", 0, 1, "図書館から学校へ戻った。"), ("a", 0, 2, "学校の裏山に灯台が見える。"), ("a", 0, 3, "灯台と手紙と学校の話。")]
    adj = B.order_pairs(rows)
    assert adj == {("図書館", "学校"): ({1}, {0})}
    anyw = B.order_pairs(rows, adjacent=False)
    assert anyw[("学校", "灯台")] == ({2}, {3}) and ("図書館", "学校") in anyw
    s = B.order_summary(rows)
    assert s["隣り合った語"]["両方の順が有る組"] == 1 and s["同じ行の中の語"]["その順だけの行が両方に有る組"] == 2
    assert s["隣り合った語"]["例"] == [dict(語=["図書館", "学校"], 先の順の行=1, 逆の順の行=1)]
