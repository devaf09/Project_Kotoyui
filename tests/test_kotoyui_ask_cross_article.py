"""別の記事の混ざりの診断の道具の形のテスト（束は手で組む。記事の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_cross_article_run as X  # noqa: E402

FLAT, ROLE = X.MODES


def bundle(at, verb, **kids):
    """動作と、役ごとの語 → 束。"""
    return dict(述語の位置=at, 述語=verb, 語=[dict(原形=verb, 役="述語", 段=0)] + [dict(原形=w, 役=r, 段=1) for r, w in kids.items()], 接続=[])


def output(article, rows, asks=()):
    """1 記事ぶんの出力の形（点と首位は、道具と同じ決まりで付けて残す）。"""
    res = {"記事": article, "行ごとの候補": rows, "問いごと": []}
    for i, q in enumerate(asks, 1):
        pts = {k: {m: X.point(q, b, m) for m in X.MODES} for k, b in X.cands_of(res)}
        top = {m: [k[1:] for k in map(tuple, X.top_of({n: p[m] for n, p in pts.items()})["首位"])] for m in X.MODES}
        res["問いごと"].append({"問い": "%02d" % i, "問いの束": q, "候補": [{"行": k[1], "述語の位置": k[2], "点": p} for k, p in pts.items()], "範囲": {X.SCOPE: {"首位": top}}})
    return res


ASKS = [[bundle(3, "運ぶ", obj="鉢")], [bundle(3, "洗う", obj="皿")], [bundle(3, "読む", obj="本")], [bundle(3, "干す", obj="傘")]]
FIRST = output(1, {"1": [bundle(5, "運ぶ", obj="鉢", nsubj="職人")], "2": [bundle(3, "洗う", obj="鍋")]}, ASKS)
LATER = output(2, {"1": [bundle(3, "洗う", obj="缶"), bundle(9, "運ぶ", obj="瓶")], "10": [bundle(4, "読む", nsubj="本")]})


def test_the_three_ways_are_told_apart_and_names_go_back_to_the_article():
    res = X.run(FIRST, LATER)
    assert res["確かめ"] == {"点の合った数": 16, "点の合わない数": 0, "合わない物": [], "首位の合わない物": [], "合う": True}
    a, b, c, _ = (r["方式"][FLAT] for r in res["問いごと"])
    assert a["入り方"] == X.NONE and a["足した後"] == {"点": 2, "同点の数": 1, "首位": [[1, 1, 5]]} and [x["候補"] for x in a["後続の点の在る候補"]] == [[2, 1, 9]]
    assert b["入り方"] == X.TIED and b["足した後"]["首位"] == [[1, 2, 3], [2, 1, 3]] and b["首位に入った後続"] == [[2, 1, 3]]
    assert c["入り方"] == X.TOOK and c["足した後"] == {"点": 2, "同点の数": 1, "首位": [[2, 10, 4]]} and c["後続の点の在る候補"][0]["合った語"] == sorted(["本", "読む"])
    assert res["問いごと"][2]["方式"][ROLE]["足した後"]["点"] == 1
    assert all(r["回答"] == X.UNMEASURED for r in res["問いごと"])


def test_zero_point_top_is_marked_apart():
    res = X.run(FIRST, LATER)
    d = res["問いごと"][3]["方式"][FLAT]
    assert d["零点の首位"] is True and d["入り方"] == X.TIED and d["先頭だけ"]["同点の数"] == 2 and d["足した後"]["同点の数"] == 5 and d["後続の点の在る候補"] == []
    assert res["数え"]["零点の首位"][FLAT] == ["04"] and res["数え"]["入り方"][FLAT] == {X.NONE: ["01"], X.TIED: ["02", "04"], X.TOOK: ["03"]}


def test_a_changed_point_in_the_kept_output_is_reported():
    broken = output(1, FIRST["行ごとの候補"], ASKS)
    broken["問いごと"][0]["候補"][0]["点"][FLAT] = 9
    got = X.run(broken, LATER)["確かめ"]
    assert got["合う"] is False and got["点の合わない数"] == 1 and got["合わない物"] == [{"問い": "01", "方式": FLAT, "候補": [1, 1, 5]}]
