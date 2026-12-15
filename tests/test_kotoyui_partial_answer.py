"""部分的に読めた時の答えと聞き返しの読み出しの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_partial_answer_run as T  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402
from test_kotoyui_date_form_variants import toks_for  # noqa: E402


def test_layers_and_counts():
    lines = ["%d日目、xを%s%sへ移した。" % (d, (s + "から") if s else "", t) for d, s, t in P.TRUTH.values()]
    back = [s.replace("、", "") + "のは" for s in lines]

    def parse(s):
        if "のは" in s:
            return [(1, "x", "NOUN", 2, "nsubj", "x"), (2, "目", "NOUN", 0, "ROOT", "目")]
        s = s.replace("移しました", "移した").replace("に、", "、")
        t = toks_for(s)
        if s.startswith("30日目"):  # 6 行だけ 物 を落とす（30日目 の行が不足の行に成る）
            t = [(a, b, c, d, "dep" if e == "obj" else e, f) for a, b, c, d, e, f in t]
        return t
    mix = lines[:]
    res = T.run([dict(id="前", lines=lines), dict(id="後", lines=back), dict(id="混在", lines=mix)], {"x": "物A"}, parse)
    y = res["版ごと"]["前"]["既定"]
    assert [s["行"] for s in y["不足の行"]] == [6]
    q35 = y["問い"][-1]
    assert q35["現行"]["答え"] == "入れ物E" and q35["仮の対応"]["形"] == "最後の確認" and "物の分からない記録" in q35["仮の対応"]["再確認の候補"]
    q20 = y["問い"][3]
    assert q20["仮の対応"]["形"] == "回答" and q20["関わらない不足"]["未来の行"] == [6]
    assert y["数え"]["古い断定"] == 1 and y["数え"]["和らげた古い断定"] == 1 and y["数え"]["不要な質問"] == 0
    b = res["版ごと"]["後"]["既定"]["数え"]
    assert b["適切な不明"] == 1 and b["不要な質問"] == 1  # 日不明の不足の行は 0日目 でも関わる側に入る
    assert res["補助"]["元なし・既定"]["移動後はどこ"] == "場所C" and res["補助"]["元なし・既定"]["どこから移した"] == "不明（書かれていない）"
