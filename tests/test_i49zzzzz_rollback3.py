"""I49zzzzz 段 9 の続き（掲示板 #191、固定点 #192: 点差の 2 つの欄、寄与を 1 / 1/2 / 0 にする）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_rollback3 as R  # noqa: E402


def test_current_value_once_counted_numbers():
    r = R.measure_current()
    assert r["状態"] == 112 and r["変更時の点差で判断"] == {"正しく断定": 88, "誤って断定": 18, "確定を避けた": 4, "採点なし": 2}
    a, b = (r["値"][v] for v in R.VALUES)
    assert a["照合"] == {"一致": 84, "大きさだけ違う": 24, "符号も違う": 4, "現在値 0": 0}
    assert (a["解釈が変わった"], a["うち保留に成った"]) == (4, 0) and a["現在値で判断"]["誤って断定"] == 14
    assert b["照合"] == {"一致": 0, "大きさだけ違う": 84, "符号も違う": 4, "現在値 0": 24}
    assert (b["解釈が変わった"], b["うち保留に成った"]) == (24, 20) and b["現在値で判断"]["確定を避けた"] == 24
    # 競合の印が付いた記録は、どの欄でも「正しく断定」に入れない
    for v in R.VALUES:
        assert all(row["採点"][1] == R.SCORE[2] for row in r["値"][v]["食い違う行"] if row["競合の印"])


def test_weight_once_counted_numbers():
    r = R.measure_weight()
    w = r["世界"]
    for world in ("基本", "重複", "別人の似た用件"):
        for pick in R.PICK:
            got = [(w[world][f"{pick}・重み {x:g}"]["誤った訂正が残る"], w[world][f"{pick}・重み {x:g}"]["保留"], w[world][f"{pick}・重み {x:g}"]["訂正前へ戻る"]) for x in R.WEIGHTS]
            assert got == [(2, 0, 0), (0, 2, 0), (0, 0, 2)]
    assert all(w["競合"][f"自動・重み {x:g}"]["誤った訂正が残る"] == 2 for x in R.WEIGHTS)        # 競合は重みを変えない
    assert w["競合"]["参照・重み 0"]["訂正前へ戻る"] == 2
    assert all(v["正しい訂正の喪失"] == 0 and v["他の記録への漏れ"] == 0 and v["元の記録が不変"] for x in w.values() for v in x.values())
    assert r["重複で重みが落ちた回数"] == {"組1_Q": 1, "組2_Q": 1} and r["重複での重み"] == {"組1_Q": [0.5], "組2_Q": [0.5]}
    i = r["基本の後の入力"]
    moved = lambda k: [i[k][f"重み {x:g}"]["訂正の解釈へ動いた"] for x in R.WEIGHTS]
    assert moved(R.B.INPUTS[0]) == [0, 0, 0] and moved(R.B.INPUTS[1]) == [0, 0, 0]      # 再読・引用は 130 節の規則だけで入らない
    assert moved(R.B.INPUTS[2]) == [0, 2, 2] and moved(R.B.INPUTS[3]) == [0, 2, 2]
    assert [i[R.B.INPUTS[4]][f"重み {x:g}"]["訂正前の解釈"] for x in R.WEIGHTS] == [2, 2, 2]
    assert all(v["別の用件が変わった"] == 0 for x in i.values() for v in x.values())
