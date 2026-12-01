"""I49zzzzz 段 4 の下調べ: 外の文の係り受けの数えで、片方だけの根拠・保留・観測不足を分ける（作り物で確かめる）。"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools"), HERE]
import i49zzzzz_outside_link as L  # noqa: E402
import i49zzzzz_task_reference as R  # noqa: E402
from test_i49zzzzz_writer_reference import conv, q  # noqa: E402


def sent(noun, verb, acl=False):
    """外の文: 名詞が述語に掛かる（acl なら述語が名詞に掛かる）。"""
    if acl:
        return [(1, verb, verb, "VERB", 2, "acl"), (2, noun, noun, "NOUN", 0, "ROOT")]
    return [(1, noun, noun, "NOUN", 3, "obj"), (2, "を", "を", "ADP", 1, "case"), (3, verb, verb, "VERB", 0, "ROOT")]


def corpus():
    s = [sent("橋", "渡る")] * 3 + [sent("橋", "渡る", acl=True)] + [sent("門", "閉める")] * 4
    s += [sent("川", "渡る")] + [sent("戸", "閉める")] + [sent("橋", "見る"), sent("門", "見る"), sent("川", "見る"), sent("戸", "見る")] * 2
    return s


def mk(i, group, verb, gold, pos="VERB"):
    x, y = "橋", "門"
    us = [("佐藤", q([x, "は", "？"])), ("田中", q([y, "は", "？"])), ("鈴木", [(1, verb, pos, 0, "ROOT", verb), (2, "まだ", "ADV", 1, "advmod", "まだ")])]
    return conv(i, group, us, [x, y], gold, "進行中")


def test_links_and_count():
    assert L.links(sent("橋", "渡る")) == [("橋", "渡る")] and L.links(sent("橋", "渡る", acl=True)) == [("橋", "渡る")]
    c = L.count(corpus(), ["渡る", "閉める", "見る"])
    assert c["組"][("橋", "渡る")] == 4 and c["名"]["橋"] == 6 and c["述"]["渡る"] == 5 and c["全"] == 18 and c["文"] == 18
    raw, rt = L.ratio(c, "橋", "渡る")
    assert raw == 4 and rt > 1 and L.ratio(c, "門", "渡る") == (0, 0.0)
    assert L.count(corpus(), ["渡る"])["組"].get(("門", "閉める")) is None                     # 返事に無い述語の組はためない


def test_judge_kinds():
    c = L.count(corpus(), ["渡る", "閉める", "見る", "走る"])
    a = L.judge(mk("a", "新", "渡る", "橋"), c)
    assert a["種類"] == "片方だけ" and a["対象"] == "橋"
    assert L.judge(mk("b", "新", "閉める", "門"), c)["対象"] == "門"
    n = L.judge(mk("n", "新", "見る", "橋"), c)                                              # どちらとも同じだけ出る述語: 比が 1 を超えない
    assert n["種類"] == "どちらも無し" and n["対象"] == R.UNDECIDABLE
    assert L.judge(mk("o", "新", "走る", "橋"), c)["種類"] == "観測不足"                      # 外の文に出ない述語
    z = L.judge(mk("z", "新", "刷毛", "橋", pos="NOUN"), c)
    assert z["種類"] == "観測不足" and z["述語が無い"] and z["名詞だけ"]
    assert L.judge(mk("a", "新", "渡る", "橋"), c, min_raw=5)["種類"] == "どちらも無し"


def test_partners_swap_names_by_frequency():
    c = L.count(corpus(), ["渡る", "閉める"])
    p = L.partners(c, ["橋", "門", "塔"])
    assert set(p) == {"橋", "門"} and set(p.values()) == {"川", "戸"}                        # 出ない名詞には相手を付けない
    s = L.judge(mk("a", "新", "渡る", "橋"), c, swap=p)
    assert s["種類"] in L.KINDS


def test_measure_counts_only():
    rows = [mk("a1", "新", "渡る", "橋"), mk("a2", "新", "閉める", "門"), mk("a3", "新", "見る", "橋"), mk("u1", "不明", "見る", None), mk("u2", "不明", "渡る", None)]
    res = L.measure(rows, L.count(corpus(), ["渡る", "閉める", "見る"]))
    m = res["読み方ごと"][L.name_of(1)]
    assert m["新"] == {"会話": 3, "当たり": 2, "誤対象": 0, "保留": 1} and m["不明"]["誤対象"] == 1
    assert m["対"]["答えた内の当たり"] == "2 / 2" and m["対"]["不明で対象を返した"] == "1 / 2"
    assert res["診断"][L.name_of(1)]["新"]["片方だけの内、正解の側"] == 2
    assert res["主の板からの動き"][L.name_of(1) + "・主の板が保留した時だけ"] == {"不明 → 誤対象": 1, "過剰保留 → 当たり": 2}
    assert res["分母"]["係り受けを測れた会話（観測不足でない）"] == 5 and res["分母"]["候補の名詞"] == 2
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "渡る", "閉める"))


def test_pair_score_and_card_view():
    import i49zzzzz_writer_reference_run as RUN
    rows = []
    for k, (va, vb) in enumerate((("渡る", "閉める"), ("見る", "閉める")), 1):
        for v, verb, gold in (("A", va, "橋"), ("B", vb, "門"), ("両方", "見る", None)):
            rows.append(dict(mk(f"p{k}{v}", "不明" if gold is None else f"{v} 版", verb, gold), 対=str(k), 版=v))
    c = L.count(corpus(), ["渡る", "閉める", "見る"])
    got = {"係": L.targets(rows, c)[0][L.name_of(1)], "いつも橋": {r["ID"]: "橋" for r in rows}}
    res = L.pair_score(rows, got)
    assert res["係"]["両方の版で正解した対"] == "1 / 2" and res["係"]["片方の版だけ正解した対"] == 1 and res["係"]["どちらにも合う版で保留できた"] == "2 / 2"
    assert res["いつも橋"]["両方の版で正解した対"] == "0 / 2" and res["いつも橋"]["A 版と B 版で同じ答えを返した対"] == 2 and res["いつも橋"]["どちらにも合う版で保留できた"] == "0 / 2"
    assert res["いつも橋"]["A 版・B 版の会話"] == {"当たり": 2, "誤対象": 2, "保留": 0, "会話": 4}
    card = {"カード": "p1A", "古い問いの対象": "橋", "もう一つの作業": "門", "間の発話": "対", "最終返答の対象": "門", "最終返答の状態": "完了", "対": "1", "版": "B"}
    v = RUN.card_view(card)
    assert v["群"] == "B 版" and v["対象"] == "門" and v["対"] == "1"
    assert RUN.card_view(dict(card, 最終返答の対象="特定不能", 版="両方"))["群"] == "不明"
