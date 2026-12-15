"""入れ物の語の置き場所の 9 文の読み出しの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_container_word_run as T  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402
from test_kotoyui_date_form_variants import toks_for  # noqa: E402


def test_nine_sentences_flips_and_day23():
    def line(d, s, t, front):
        body = "xを%s%sへ移した。" % ((s + "から") if s else "", t)
        return ("%d日目、" % d + body) if front else body.replace("移した。", "移したのは%d日目です。" % d)
    front = [line(d, s, t, True) for d, s, t in P.TRUTH.values()]
    back = [line(d, s, t, False) for d, s, t in P.TRUTH.values()]
    mix = [front[0]] + back[1:]
    mask = {"x": "物A", "E": "入れ物E"}
    front = [s.replace("入れ物E", "E") for s in front]

    def parse(s):
        s = s.replace("移しました", "移した").replace("に、", "、")
        if "のは" in s:
            return [(1, "x", "NOUN", 2, "nsubj", "x"), (2, "目", "NOUN", 0, "ROOT", "目")]
        t = toks_for(s)
        if "缶" in s:  # 3 つ目の語だけ 物 を落とす並びにして、反転が出る事を確かめる
            t = [(a, b, c, d, "dep" if e == "obj" else e, f) for a, b, c, d, e, f in t]
        return t
    res = T.run([dict(id="前", lines=front), dict(id="後", lines=back), dict(id="混在", lines=mix)], mask, parse)
    assert len(res["文"]) == 9 and res["見分けた版"]["混在"] == "混在"
    assert res["文"][0]["既定"]["合う"] == dict(物=True, 元=True, 先=True, 日=True, 実行=True)
    assert any(f["欄"] == "物" and f["合う"]["缶"] is False for f in res["反転"])
    d = res["二十三日目"]
    assert d["手渡し"]["答え"] == "入れ物E" and d["既定"]["今の決まり"]["結果"] == "確定" and d["既定"]["今の決まり"]["答え"] == "鞄"
