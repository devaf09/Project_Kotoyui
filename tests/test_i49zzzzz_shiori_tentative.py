"""栞・仮番号の対照 v0.1 の確かめ（架空の文）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_tentative as T  # noqa: E402

EV = [dict(出典="a", 文="客が鍋を置いた。"), dict(出典="b", 文="別の客が籠を置いた。")]
CONDS = {"番号なし": None, "番号 17/83": {"a": 17, "b": 83}, "番号 83/17": {"a": 83, "b": 17}}
UT = [dict(ID="F0", 文=None, 参考=None), dict(ID="F1", 文="さっきの人は？", 参考=None),
      dict(ID="F2", 文="鍋を置いた方は甲さんです。", 参考="a"), dict(ID="F3", 文="籠を置いた方は甲さんです。", 参考="b")]


def test_numbers_do_not_change_source_and_no_person_made():
    rows = T.run(EV, CONDS, UT, [dict(ID="F4", 文="それ、どうなった？", 参考=None)])
    got = {(r["条件"], r["ID"]): r["照合口"]["出典"] for r in rows}
    for c in CONDS:
        assert got[(c, "F0")] is None and got[(c, "F1")] == T.HOLD and got[(c, "F2")] == "a" and got[(c, "F3")] == "b"
    assert got[("空の状態", "F4")] == T.HOLD
    assert all(r["人物の数"] == 0 and r["出典と番号の保持"] and r["人物"] == T.NOT_WIRED for r in rows)
    assert all(T.invariance(rows, set(CONDS)).values()) and T.wrong(rows) == 0


def test_receive_does_not_touch_state():
    s0 = T.new_state(EV, {"a": 17, "b": 83})
    s1, _ = T.receive(s0, "鍋を置いた方は甲さんです。")
    assert s0["記録"] == [] and len(s1["記録"]) == 1 and s1["出来事"] == s0["出来事"]
