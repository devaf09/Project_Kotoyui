"""I49zzzzz P0-B の続き（掲示板 #333: 既存の開いている問いの板が答え待ちを引き継げるか）の確かめ。文はリポジトリに無いので、自分で作った会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b31 as B  # noqa: E402

ROWS = {"1": "甲「赤い桶は寺へ。」", "2": "乙「赤い桶、朝の荷に積めた？」", "3": "丙「鍵、見た？」", "4": "甲「鍵は棚だよ。」", "5": "乙「朝の荷の話だけど、午後に運ぶね。」"}


def test_quote_form_has_no_speaker_and_joins():
    mat = dict(行=ROWS, 時点=["2", "3", "4"])
    m = B.measure(mat)
    assert m["入力A"]["発話の数"] == 1
    assert m["入力B_話し手"] == [""] * 5
    assert m["不足する入力"] == ["候補（作業の名前）", "話し手の印（印：の形）"]
    for x in m["結果"].values():
        assert all(not v["開いた"] for v in x["時点"].values())
        assert x["全部を渡した時"]["対象"] == "手掛かり無し"


def test_colon_form_with_candidates_opens_and_closes():
    rows = {"1": "甲：赤い桶は寺へ。", "2": "乙：赤い桶、朝の荷に積めた？", "3": "丙：鍵、見た？", "4": "甲：鍵は棚だよ。", "5": "丙：朝の荷の話だけど、間に合わなかった。"}
    mat = dict(行=rows, 時点=["2", "3", "4"], 候補=["赤い桶", "鍵"])
    m = B.measure(mat)
    assert m["不足する入力"] == []
    x = m["結果"][B.W.BOARD_HOLD]
    assert [q["候補"] for q in x["時点"]["2"]["開いた"]] == [["赤い桶"]]
    t4 = {q["候補"][0]: q["閉"] for q in x["時点"]["4"]["開いた"]}
    assert t4 == {"赤い桶": False, "鍵": True}
    assert x["全部を渡した時"]["対象"] == "赤い桶" and x["全部を渡した時"]["問いの行"] == "2"
