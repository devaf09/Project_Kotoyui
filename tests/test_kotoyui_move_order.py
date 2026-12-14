"""移動の順の読み出し v0.1 の確かめ（解析は手作りの並び。GiNZA は使わない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_move_order_run as M  # noqa: E402


def line(time, obj, a, b, wrong_head=False):
    """「（時点、）obj を a から b に 移した。」の解析の並び。wrong_head: を の語を述語でなく a に掛ける（解析の外れの真似）。"""
    toks, n = [], 0

    def add(lemma, upos, head, dep):
        nonlocal n
        n += 1
        toks.append([n, lemma, upos, head, dep, lemma])
        return n

    if time:
        add(time, "ADV", -1, "advmod"), add("、", "PUNCT", n, "punct")
    o = add(obj, "NOUN", -1, "obj"), add("を", "ADP", n, "case")
    f = add(a, "NOUN", -1, "obl"), add("から", "ADP", n, "case")
    t = add(b, "NOUN", -1, "obl"), add("に", "ADP", n, "case")
    root = add("移す", "VERB", 0, "ROOT")
    for x in toks:
        if x[3] == -1:
            x[3] = f[0] if wrong_head and x[0] == o[0] else root
    return [tuple(x) for x in toks]


def test_extract_by_particles_even_with_wrong_head():
    e = M.extract(line("朝", "甲", "い", "ろ"))
    assert (e["対象"], e["出発"], e["到着"], e["時点"], e["述語に掛かる"]) == ("甲", "い", "ろ", "朝", 3)
    e = M.extract(line(None, "甲", "い", "ろ", wrong_head=True))
    assert (e["対象"], e["出発"], e["到着"], e["時点"], e["述語に掛かる"]) == ("甲", "い", "ろ", None, 2)


def test_chain_only_when_unique():
    ex = [dict(出発="ろ", 到着="は"), dict(出発="い", 到着="ろ"), dict(出発="は", 到着="に")]
    assert M.chain(ex) == ["い", "ろ", "は", "に"]
    assert M.chain([dict(出発="い", 到着="ろ"), dict(出発="ろ", 到着="い")]) is None      # 往復は始まりが決まらない
    assert M.chain([dict(出発=None, 到着="ろ")]) is None


def test_questions_and_summary_shape():
    qs = M.questions("甲", ["朝", "昼", "夕方"])
    assert len(qs) == 7 and [q["鎖の位置"] for q in qs] == [3, 1, 2, 2, 1, 2, 3]


def test_time_marked_wrapper_only_touches_bare_head_word():
    adv = [(1, "朝", "ADV", 5, "advmod", "朝"), (2, "、", "PUNCT", 1, "punct", "、"), (3, "甲", "NOUN", 5, "obj", "甲"),
           (4, "を", "ADP", 3, "case", "を"), (5, "移す", "VERB", 0, "ROOT", "移し")]
    w = M.time_marked(lambda text: adv)
    assert w("朝、甲を移した。")[0][2:5] == ("NOUN", 5, "obl") and w("朝、甲を移した。")[1:] == adv[1:]
    assert w("朝、甲を移した？")[0] == adv[0]                                   # 問いの文は変えない
    plain = [(1, "甲", "NOUN", 3, "obj", "甲"), (2, "を", "ADP", 1, "case", "を"), (3, "移す", "VERB", 0, "ROOT", "移し")]
    assert M.time_marked(lambda text: plain)("甲を移した。") == plain            # 読点の前の語が無ければ変えない


def test_judge_same_rule_as_core_margin():
    assert M.judge({}) == ("未確定", None)
    assert M.judge({"い": 1.0, "ろ": -0.002}) == ("回答", "い")                      # 0 以下の候補は数えない
    assert M.judge({"い": 1.0, "ろ": 0.99}) == ("割れ", None)
    assert M.judge({"い": 1.0, "ろ": 0.5}) == ("回答", "い")


def test_null_view_puts_missing_words_on_a_non_place_candidate():
    c = lambda kind, df, sup: dict(種類=kind, 出た行の数=df, 重み=round(1 - df / 3, 4) if df else 0.0, 支持=sup)
    only_common = dict(成分=[c("共通の語", 3, {"い": 1.0, "ろ": -0.002})])
    assert M.null_view(only_common)["答え"] == "い"                                  # 問いが行を選ばない時は、そのまま読む
    timed = dict(成分=[c("区別できる語", 1, {"ろ": 1.0}), c("共通の語", 3, {"い": 1.0})])
    assert M.null_view(timed)["答え"] == "ろ"                                        # 区別できる語が選ぶ
    missing = dict(成分=[c("行に無い語", 0, {}), c("共通の語", 3, {"い": 1.0})])
    v = M.null_view(missing)
    assert v["状態"] == "聞いていない" and v["答え"] is None and v["支持"][M.NULL] == 1.0


def test_custom_counts_plan_answers(monkeypatch):
    """問い 1 つの形: 予定の行の到着を答えたら「予定を答えた」に数える（核と見方は手作りの返事で差し替え）。"""
    class FakeBot:
        def __init__(self, parse=None):
            pass

        def say(self, text):
            pass

        def ask(self, q):
            return dict(回答="は", 種類="回答", 聞き返し=None, 保留の理由=None, 根拠=[dict(行=3)], 候補=[dict(場所="は", 支持=1.0, 割合=1.0)], 記録={})

    monkeypatch.setattr(M.B, "Bot", FakeBot)
    monkeypatch.setattr(M, "split_votes", lambda lines, q, parse: dict(成分=[], 区別できる語の票が在る=False, 見方={
        v: dict(支持={"は": 1.0}, 状態="回答", 答え="は") for v in M.VIEWS}))
    lines = ["l1", "l2", "l3"]
    parse = lambda text: line("朝", "甲", "い", {"l1": "ろ", "l2": "に", "l3": "は"}[text])
    res = M.custom([dict(id="B1", lines=lines)], parse, "問い", {"B1": "に"}, trap="は")
    d = res["まとめ"]["B"]
    assert d["核の合う"] == 0 and d["核が予定を答えた"] == 1 and d["新しさ"]["予定を答えた"] == 1
    assert res["例"][0]["根拠の行"] == [3] and res["例"][0]["正しい根拠の行"] == [2]
