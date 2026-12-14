"""報告の出典の読み出しの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_report_source_run as S  # noqa: E402


def relay(who):
    return [(1, who, "NOUN", 9, "nsubj", who), (2, "は", "ADP", 1, "case", "は"),
            (3, "p", "NOUN", 7, "nmod", "p"), (4, "の", "ADP", 3, "case", "の"),
            (5, "x", "NOUN", 6, "obj", "x"), (6, "移す", "VERB", 7, "acl", "移し"),
            (7, "報告", "NOUN", 9, "obj", "報告"), (8, "を", "ADP", 7, "case", "を"),
            (9, "伝える", "VERB", 0, "ROOT", "伝え"), (10, "た", "AUX", 9, "aux", "た")]


DIRECT = [(1, "x", "NOUN", 3, "obj", "x"), (2, "を", "ADP", 1, "case", "を"),
          (3, "移す", "VERB", 0, "ROOT", "移し"), (4, "た", "AUX", 3, "aux", "た")]


def parse(s):
    for who in ("司書", "助手"):
        if s.startswith(who):
            return relay(who)
    return DIRECT


def test_relays_share_source_candidate_and_are_paired_not_merged():
    res = S.run({"物": "x", "人": "p"}, parse)
    r1 = res["文"]["R1"]["読み"]
    assert r1["伝達者"] == "司書" and r1["原文の報告者の候補"] == ["人物A"]
    assert r1["出来事"]["物"] == "物A" and not r1["出来事"]["完了"]
    assert ["R1", "R2"] in res["まとめ"]["再生の重複の候補"]
    assert "D1" in res["まとめ"]["原文が未確定"] and res["文"]["D1"]["読み"]["伝達者"] == "話し手"
