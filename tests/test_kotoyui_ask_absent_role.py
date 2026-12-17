"""無い役の点の診断の道具の形のテスト（束は手で組む。記事の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_absent_role_run as A  # noqa: E402

E = A.E


def bundle(at, verb, kids=(), links=()):
    ws = [dict(位置=at, 原形=verb, 品詞="VERB", 役="述語", 段=0)] + [dict(位置=i, 原形=w, 品詞="NOUN", 役=r, 段=1) for i, r, w in kids]
    return dict(述語の位置=at, 述語=verb, 述語の品詞="VERB", 語=ws, 接続=[dict(位置=i, 向き=d, 掛かり方=r) for i, d, r in links], 大きさ=len(ws))


LINE = [bundle(5, "運ぶ", [(1, "nsubj", "職人"), (2, "nsubj", "娘"), (3, "obj", "鉢")], [(9, "上", "advcl")]), bundle(9, "洗う", [(7, "nsubj", "客")], [(5, "下", "advcl")])]
OUTS = [{"記事": 1, "行ごとの候補": {"1": LINE}}]
REPLIES = {"文": []}


def kept():
    """出来事の板の道具の出力の形（同じ番号の付け方で、在る組だけ）。"""
    jobs = A.jobs_of(OUTS, REPLIES)
    sym = A.symbols_of(jobs)
    return {"範囲ごと": [dict(範囲=kind, 名=name, **E.scope_run(ev, links, given, sym)) for kind, name, ev, links, given in jobs]}


def test_every_name_and_role_is_asked_and_the_kept_output_is_met():
    res = A.run(OUTS, REPLIES, kept())
    assert res["確かめ"]["合う"] and res["確かめ"]["合った数"] == 5 * 2 * 5
    cell = res["行ごと"][0]
    assert [(x["名"][2], x["役"], x["分け"]) for x in cell["組"]] == [(5, "述語", A.ONE), (5, "nsubj", A.MANY), (5, "obj", A.ONE), (9, "述語", A.ONE), (9, "nsubj", A.ONE), (9, "obj", A.NONE)]
    assert cell["対の全部"] == 5
    top = [t for t in res["数え"] if t["次元"] == 1024]
    assert len(top) == 5 and all(t["対で以上"] == 0 and t["例の在る行"] == [0, 1] and t["例の在る行_少ない"] == [0, 1] and t["例の在る行_多い"] == [0, 0] for t in top)


def test_a_changed_number_in_the_kept_output_stops_the_run():
    old = kept()
    old["範囲ごと"][0]["波"][0]["組"][0][4] += 0.1
    res = A.run(OUTS, REPLIES, old)
    assert res["確かめ"]["合わない数"] == 1 and "行ごと" not in res


def test_counts_of_pairs_and_overlap():
    def x(kind, best, gap):
        return {"分け": kind, "最高点": best, "次点との差": gap, "首位が答えの中": None if kind == A.NONE else True}
    rows = [x(A.ONE, 1.0, 0.9), x(A.MANY, 0.6, 0.1), x(A.NONE, 0.6, 0.2), x(A.NONE, 0.3, 0.05)]
    assert A.pairs(rows) == (1, 4)
    got = A.summary(rows)
    assert got["最高点"]["無い組のうち最小以上"] == {A.ONE: 0, A.MANY: 1} and got["次点との差"]["無い組のうち最小以上"] == {A.ONE: 0, A.MANY: 1}
    assert got["最高点"]["散らばり"][A.NONE] == {"数": 2, "最小": 0.3, "真ん中": 0.6, "最大": 0.6}
    assert A.top_two({"鉢": 0.5, "皿": 0.5, "客": 0.1}) == (0.5, 0.0, {"鉢", "皿"})
