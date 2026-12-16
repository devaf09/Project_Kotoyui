"""取り出した解き方を口に渡す診断の道具の形のテスト（空の解析と、手で組んだ値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_act_run as A  # noqa: E402


class FakeL:
    def table(self):
        return []


def rows_hand():
    return [dict(行=1, 表=dict(結果="保留", 足りない=["物"]), 読み=dict(物=None, 先="缶", 日=12)),
            dict(行=2, 表=dict(結果="保留", 足りない=["先"]), 読み=dict(物="鉛筆", 先=None, 日=12))]


def test_material_fixed():
    assert len(A.ASKS) == 14 and A.MAIN == ("分離", "直接") and A.CUE == "形だけ"
    assert A.MAKE["揃った行と物の欠けた行"][2] == "そのまま答える" and set(A.WANT) <= set(A.MAKE)


def test_passing_blanks_only_the_gap_point():
    assert A.passing(dict(物="鉛筆", 先="缶", 日=12, 時刻=["朝"]), "物") == dict(欄="物", 値=dict(物=None, 先="缶", 日=12))


def test_act_opens_only_when_told_and_only_passable_points():
    req = dict(物="鉛筆", 先="缶", 日=12)
    pts = [["S-1", "物"], ["S-1", "時刻"]]
    assert A.act(FakeL(), rows_hand(), req, pts, False) == dict(渡した点=[], 開いた=[], 口が無い点=[])
    a = A.act(FakeL(), rows_hand(), req, pts, True)
    assert a["渡した点"] == ["物"] and a["開いた"] == [["物", 1]] and a["口が無い点"] == ["時刻"]


def test_grade_separates_wanted_and_unwanted():
    j = A.grade("物が欠け", "その点を聞く", dict(開いた=[["物", 1]]))
    assert j["開くべきで開いた"] == ["物"] and not j["開かなくて良いのに開いた"]
    k = A.grade("揃った行と物の欠けた行", "そのまま答える", dict(開いた=[["物", 2]]))
    assert k["開かなくて良いのに開いた"] == ["物"]
    assert A.grade("欠け", "その点を聞く", dict(開いた=[]))["聞くべきだが口が無い"] == ["時刻"]


def test_run_with_empty_parse_keeps_shape():
    res = A.run(lambda s, sents=False: [])
    assert "数え" in res and A.lines_of(res)
