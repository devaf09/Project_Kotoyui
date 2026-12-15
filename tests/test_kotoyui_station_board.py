"""200 行と保存した語板の揺れの形のテスト（小さな手作りの語板。GiNZA は通さない）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "past"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import kotoyui_station_board_run as T  # noqa: E402
from test_i48ab_long_grain import sent  # noqa: E402
from test_i48ap_ar import model  # noqa: E402


def test_line_wobble_and_overlap():
    m = model()
    r = T.line_wobble(m, m.S, sent("犬"))
    assert r["間"] == 3 and r["比べられる間"] + r["同点"] == 3 and r["未知語"] == 0
    assert r["揺れ"] is None or 0 <= r["揺れ"] <= 1
    empty = T.line_wobble(m, m.S, dict(id="e", text="", toks=[dict(form="。", lemma="。", upos="PUNCT", xpos="", dep="punct")]))
    assert empty["間"] == 0 and empty["揺れ"] is None
    rows = {1: dict(揺れ=0.9), 2: dict(揺れ=0.5), 3: dict(揺れ=0.5), 4: dict(揺れ=0.1), 5: dict(揺れ=None)}
    o = T.top_overlap(rows, {2, 5}, top=2)
    assert o["測れた行"] == 4 and o["困難で測れた行"] == 1 and o["上位の困難"] == [0, 1] and o["偶然の見込み"] == 0.5


def test_observe_groups():
    m = model()
    sents = [sent(n) for n in ("犬", "猫", "友達")]
    lines = ["a", "xb", "c"]
    check = {"物": "物A", "対象": [{"行": 1}, {"行": 2}]}
    result = {"読み方": {"既定": {"行": [{"行": 1, "表": {"結果": "保留"}}, {"行": 2, "表": {"結果": "記録"}}, {"行": 3, "表": {"結果": "保留"}}],
                                "誤登録の行": []}}}
    res = T.observe(m, m.S, sents, lines, check, {"x": "物A"}, result)
    assert res["困難の行"] == {"表に入らない": [1], "誤登録": []}
    assert res["群"]["困難"]["行"] == 1 and res["群"]["対象の外"]["行"] == 1 and res["語の在る対象の外の行"] == {}
