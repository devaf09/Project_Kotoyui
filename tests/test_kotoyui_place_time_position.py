"""10 行の所在と日付の位置の読み出しの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_place_time_position_run as T  # noqa: E402


def front(day, src, dst):
    return [(1, str(day), "NUM", 2, "compound", str(day)), (2, "日", "NOUN", 3, "compound", "日"), (3, "目", "NOUN", 10, "obl", "目"),
            (4, "、", "PUNCT", 3, "punct", "、"), (5, "x", "NOUN", 10, "obj", "x"), (6, "を", "ADP", 5, "case", "を"),
            (7, src, "NOUN", 10, "obl", src), (8, "から", "ADP", 7, "case", "から"), (9, dst, "NOUN", 10, "obl", dst),
            (10, "移す", "VERB", 0, "ROOT", "移し"), (11, "へ", "ADP", 9, "case", "へ"), (12, "た", "AUX", 10, "aux", "た")]


def parse(s):
    for i, (d, src, dst) in T.TRUTH.items():
        if s.startswith("%d日目、" % d):
            return front(d, src or "z", dst)
    return front(99, "z", "w")


def test_hand_ledger_is_five_of_five_and_front_lines_register():
    lines = ["%d日目、xを%sから%sへ移した。" % (d, s or "z", t) for d, s, t in T.TRUTH.values()]
    res = T.run([dict(id="前", lines=lines)], {"x": "物A"}, parse)
    assert res["手渡し"]["数え"] == dict(場所が合う=5, 根拠まで合う=5, 適切な不明=1)
    v = res["版ごと"]["前"]
    assert v["既定"]["件数"]["記録"] == 10 and v["既定"]["数え"]["根拠まで合う"] == 5 and len(v["既定"]["誤った記録"]) == 1  # 4 行目は元が z で移動として入る
    assert v["行"][0]["観測"]["日付の語"][0]["掛かる先"] == "移す"
