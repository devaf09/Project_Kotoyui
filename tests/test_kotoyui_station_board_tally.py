"""455 節の出力の読み直しの形のテスト（手で置いた行の値）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_station_board_tally_run as T  # noqa: E402


def r(gaps, comp, mis, ranks, out=0):
    return dict(間=gaps, 比べられる間=comp, 首位不一致=mis, 元の順位=ranks, 候補の外=out)


def test_recount_and_groups():
    rows = {"1": r(7, 7, 4, [1, 2]), "2": r(7, 7, 3, [1, 4]), "3": r(7, 14, 6, [2], 1), "4": r(7, 7, 3, [1, 1]),
            "5": r(5, 5, 1, [1]), "6": r(7, 7, 0, [1, 1])}
    board_out = {"行": rows, "困難の行": {"表に入らない": [2], "誤登録": [3]}}
    check = {"物": "物A", "対象": [{"行": n, "物": "物A" if n < 4 else "物B"} for n in range(1, 7)]}
    res = T.run(board_out, check)
    t = T.recount_top({int(k): v for k, v in rows.items()}, {2, 3}, top=2)
    assert t["境界より上の行"] == [1] and t["境界"] == "3/7" and len(t["境界の同点の行"]) == 3   # 6/14 = 3/7 は同点
    assert t["ちょうど6行の困難"] == [0, 1] and t["同点を全部入れた困難"] == 2
    g = res["間の数をそろえた比べ"]
    assert g["困難"]["行"] == 2 and g["残り"]["行"] == 3 and g["困難"]["候補の外"] == 1 and g["対象で間の数が違う行"] == 1
    assert g["困難"]["元の順位の逆数の平均"] == round(((1 + .25) / 2 + .5 / 2) / 2, 4)
    assert g["分け"]["それ以外"]["困難"]["行"] == 0 and g["分け"]["物Aの移動"]["困難"]["行"] == 2
