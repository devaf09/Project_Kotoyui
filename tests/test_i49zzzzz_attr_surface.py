"""属性で対象を選ぶ比べ v0.1 の確かめ（手で作った小さな語板と語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49m_attr_base as AB  # noqa: E402
import i49zzzzz_attr_surface as A  # noqa: E402

COMMON = {"A": {"を": 1.0, "が": 1.0}}


def w(name, cls):
    return dict(name=name, pos="名詞", attrs=dict(COMMON, D={cls: 1.0}))


BOARD = [w("茶", "液"), w("湯", "液"), w("餅", "固"), w("団子", "固"), w("液物", "液"), w("固物", "固")]
LINES = {"p1": ["茶"], "p2": ["餅"], "r液": ["液物"], "r固": ["固物"], "r無": ["謎"]}
parse = lambda s: [(i + 1, x, "NOUN", 0, "dep", x) for i, x in enumerate(LINES[s.split("「")[0]])]


def item(reply):
    return dict(id="x", lines=["p1「…」", "p2「…」", reply + "「…」"])


def test_class_difference_surfaces_without_naming_a_band():
    attr = AB.AttrBase(BOARD)
    a = A.decide(item("r液"), parse, attr)
    b = A.decide(item("r固"), parse, attr)
    assert a["選んだ行"] == 1 and b["選んだ行"] == 2
    assert a["差に残った属性"][0]["属性"] == "D:液" and all(x["属性"].startswith("D:") for x in a["差に残った属性"])


def test_mean_subtraction_sinks_shared_attributes():
    attr = AB.AttrBase(BOARD)
    m = A.global_mean(attr)
    raw = A.decide(item("r液"), parse, attr)["点"]
    sub = A.decide(item("r液"), parse, attr, m)["点"]
    assert raw[2] > 0.5 and sub[2] < 0 < sub[1] and sub[1] - sub[2] > raw[1] - raw[2]


def test_missing_word_is_recorded_and_not_chosen():
    r = A.decide(item("r無"), parse, AB.AttrBase(BOARD))
    assert r["選んだ行"] is None and r["返事の行"]["項目なし"] == ["謎"] and r["点"] is None


def test_band_only_run_is_separate():
    out = A.run([item("r液")], parse, AB.AttrBase(BOARD), AB.AttrBase(BOARD, bands=["D"]))["x"]
    assert set(out) == {"② 全帯", "⑤ 平均を引く", "④ 帯を指定（補助付き）"} and out["④ 帯を指定（補助付き）"]["点"][2] == 0.0
