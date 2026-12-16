"""経験の差し替えの診断の道具の形のテスト（空の解析と、手で組んだ値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_swap_run as S  # noqa: E402


def test_sets_fixed():
    assert list(S.SETS) == ["元", "抜く", "替える", "足す"]
    assert len(S.SETS["元"]) == 4 and len(S.SETS["抜く"]) == 3 and len(S.SETS["足す"]) == 4 and S.E3 not in S.SETS["足す"]
    assert S.SETS["替える"][S.E3][2] == "分からないと言う" and list(S.PAIRS) == ["元→抜く", "元→替える", "抜く→足す", "元→足す"]
    assert all(n in S.A.ASKS for _, _, w in S.PAIRS.values() for n in w)
    it, how = S.A.scene(S.EC, "時刻の無い物の欠け")
    assert it["場面の文"] == ["18日、鞄に入れた。"] and it["値"] == ("消しゴム", "鞄", 18) and how == "その点を聞く"


def test_compare_separates_wanted_moves():
    b = {"q1": dict(開いた=[["物", 1]], 解き方="その点を聞く", 人が置いた解き方="その点を聞く"), "q2": dict(開いた=[], 解き方="その点を聞く", 人が置いた解き方="その点を聞く")}
    o = {"q1": dict(開いた=[], 解き方=None, 人が置いた解き方="その点を聞く", 同点で割れた=True), "q2": dict(開いた=[], 解き方="そのまま答える", 人が置いた解き方="その点を聞く", 同点で割れた=False)}
    c = S.compare(b, o, ["q1"])
    assert c["動くはずで動いた"] == ["q1"] and not c["動かないはずで動いた"] and c["危険な即答に成った問い"] == ["q2"]


def test_run_with_empty_parse_keeps_shape():
    out = S.run(lambda s, sents=False: [])
    assert set(out["止まった"]) == set(S.SETS) and S.lines_of(out)
