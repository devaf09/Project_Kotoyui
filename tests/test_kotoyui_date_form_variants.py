"""日付の形の変種と保留の仮集計の読み出しの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_date_form_variants_run as T  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402


def toks_for(s):
    """「[N日目…]xを<src>から<dst>へ移した。」の並び。src が無ければ から の句なし。"""
    m = re.match(r"^(?:(\d+)日目[、に]*)?xを(?:(\w+?)から)?(\w+?)へ移した。$", s)
    d, src, dst = m.groups()
    t, i = [], 1
    if d:
        t += [(1, d, "NUM", 2, "compound", d), (2, "日", "NOUN", 3, "compound", "日"), (3, "目", "NOUN", 20, "obl", "目")]
        i = 4
    t += [(i, "x", "NOUN", 20, "obj", "x"), (i + 1, "を", "ADP", i, "case", "を")]
    i += 2
    if src:
        t += [(i, src, "NOUN", 20, "obl", src), (i + 1, "から", "ADP", i, "case", "から")]
        i += 2
    t += [(i, dst, "NOUN", 20, "obl", dst), (i + 1, "へ", "ADP", i, "case", "へ"), (20, "移す", "VERB", 0, "ROOT", "移し"), (21, "た", "AUX", 20, "aux", "た")]
    return t


def test_variants_and_hold_tally_shape():
    front = ["%d日目、xを%s%sへ移した。" % (d, (s + "から") if s else "", t) for d, s, t in P.TRUTH.values()]
    back = ["xを%s%sへ移したのは%d日目です。" % ((s + "から") if s else "", t, d) for d, s, t in P.TRUTH.values()]
    mask = {"x": "物A", "E": "入れ物E", "C": "場所C"}
    front = [s.replace("入れ物E", "E").replace("場所C", "C") for s in front]

    def parse(s):
        if "のは" in s or "ありま" in s:
            return [(1, "x", "NOUN", 2, "nsubj", "x"), (2, "目", "NOUN", 0, "ROOT", "目")]
        return toks_for(s)
    res = T.run([dict(id="後", lines=back), dict(id="前", lines=front)], mask, parse)
    assert res["見分けた版"] == dict(前="前", 後="後", 混在=None)
    six = [x for x in res["変種"] if x["行"] == 6]
    assert [x["組"] for x in six] == ["元の文"] * 4 + ["元の交替"] * 4
    assert all(x["既定"]["合う"] == dict(物=True, 元=True, 先=True, 日=True, 実行=True) for x in six)
    three = [x for x in res["変種"] if x["行"] == 3 and x["組"] == "元なし"]
    assert len(three) == 4 and all("から" not in x["文"] and x["既定"]["合う"]["元"] for x in three)
    h = res["保留の仮集計"]["前"]["既定"]
    assert h["保留"]["数え"] == h["今の決まり"]["数え"] and h["保留で避けた行"] == [] and h["保留で失った行"] == []
    assert [q["文の中の日"] for q in res["問いの解析"]] == [None, None]
