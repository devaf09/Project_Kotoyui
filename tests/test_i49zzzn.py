"""I49zzzn: 話題が戻る所の続きを文だけで選ぶ（作り物の対話で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzn_real_detour as N  # noqa: E402


def test_questions_conditions():
    tags = list("AAABBBAAACCBB")
    qs, st = N.questions(tags)
    by = {q["s"]: q for q in qs}
    assert st["場面"] == 5
    assert by[6]["条件"] == "戻る" and by[6]["正解"] == 7 and by[6]["外れ"] == 11      # A へ戻る。外れは後の B
    assert by[3]["条件"] == "初めて替わる" and by[3]["外れ"] == 6                        # B は初めて。外れは後の A
    assert by[4]["条件"] == "続く"
    assert 0 not in by and 1 not in by                                                 # 初めの場面は、前の場面が無い
    assert st["次が別の話題"] >= 1 and st["作れない"] >= 1


def _dialogue(k):
    a = [("A", f"あか{k}いろの部屋で本を読む その{i}") for i in range(4)]
    b = [("B", f"みど{k}りの庭で花を植える その{i}") for i in range(4)]
    return a + b + [("A", f"あか{k}いろの部屋へ戻ろう"), ("A", f"あか{k}いろの部屋で本を読む 続き")] + b


def test_return_world():
    r = N.measure([_dialogue(k) for k in range(6)])
    x = r["全部の問い"]["読み方"]
    assert x["束を引く（0）"]["条件ごと"]["戻る"] == 1.0 and x["前の行だけ"]["条件ごと"]["戻る"] == 1.0
    assert r["材料の数"]["対話"] == 6 and r["全部の問い"]["条件ごとの問"]["戻る"] == 6


def test_swapped_world_is_near_chance():
    D = [_dialogue(k) for k in range(12)]
    r = N.measure(D, swap=True)
    for m in N.NAMES:
        v = r["全部の問い"]["読み方"][m]["当たり"]
        assert 0.25 <= v <= 0.75, (m, v)
