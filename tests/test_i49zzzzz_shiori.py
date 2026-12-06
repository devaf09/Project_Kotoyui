"""試験環境「栞」の会話段（掲示板 #413・#415）の確かめ。文は手で作る。GiNZA は使わず、語の並びは手で作った物を渡す。"""
import copy
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_attach as A  # noqa: E402
import i49zzzzz_p0b41 as Q  # noqa: E402
import i49zzzzz_shiori as S  # noqa: E402

ITEM = dict(ID="X",
            用件=[dict(名="草取り", 問い="草取りはどう？", 日誌="草取りで草を抜いた。"), dict(名="棚拭き", 問い="棚拭きはどう？", 日誌="棚拭きで棚を拭いた。")],
            記録=[dict(名="R1", 文="東の草取りで鎌を使った。"), dict(名="R2", 文="西の草取りで鎌を使った。")],
            発話=[dict(番号="X.01", 話者="甲", 文="東の続きで草も抜いた。"),
                  dict(番号="X.02", 話者="甲", 文="草取りの追加です。", 返答=[dict(番号="X.02.A", 文="西の方です。"), dict(番号="X.02.B", 文="追加の件です。")])])
KEYS = {"X": {"X.01": dict(用件="草取り", 宛先="R1"), "X.02": dict(用件="草取り", 宛先=S.HOLD), "X.02.A": dict(宛先="R2"), "X.02.B": dict(宛先=S.HOLD)}}


def toks(noun, verb):
    return [(1, noun, "NOUN", 3, "obj", noun), (2, "を", "ADP", 1, "case", "を"), (3, verb, "VERB", 0, "root", verb)]


def fake_parse(text, sents=False):
    t = toks("草", "抜く") if "草" in text else toks("棚", "拭く")
    return [t] if sents else t


def test_same_as_p0b41_for_attach_methods():
    res = S.run_item(ITEM)
    old = Q.observe(dict(用件=ITEM["用件"], 記録=ITEM["記録"], 後報=ITEM["発話"]))
    for row, o in zip(res["行"], old):
        for m in A.METHODS2:
            assert row["用件"][m]["選んだ"] == (S.HOLD if o["用件"][m]["選んだ"] == Q.HOLD else o["用件"][m]["選んだ"])
            assert row["宛先"][m]["選んだ"] == (S.HOLD if o["記録"][m]["選んだ"] == Q.HOLD else o["記録"][m]["選んだ"])


def test_ask_only_when_cue_holds_and_replies_read_alone():
    res = S.run_item(ITEM)
    a, b = res["行"]
    assert a["宛先"][S.CUE]["選んだ"] == "R1" and a["聞き返し"]["聞き返した"] is False and a["聞き返し"]["返答"] == []
    assert b["宛先"][S.CUE]["選んだ"] == S.HOLD and b["聞き返し"]["聞き返した"] is True
    got = {x["番号"]: x["宛先"][S.CUE]["選んだ"] for x in b["聞き返し"]["返答"]}
    assert got == {"X.02.A": "R2", "X.02.B": S.HOLD}


def test_diary_reader_needs_parse():
    assert S.run_item(ITEM)["行"][0]["用件"][S.DIARY]["選んだ"] == S.SKIP
    assert S.run_item(ITEM, fake_parse)["行"][0]["用件"][S.DIARY]["選んだ"] == "草取り"


def test_keys_in_input_stop_the_run():
    bad = copy.deepcopy(ITEM)
    bad["発話"][0]["正解"] = "R1"
    with pytest.raises(AssertionError):
        S.run_item(bad)
    bad = copy.deepcopy(ITEM)
    bad["札"] = {}
    with pytest.raises(AssertionError):
        S.run_item(bad)


def test_input_not_changed_and_order_free():
    item = copy.deepcopy(ITEM)
    res = S.run_item(item)
    assert item == ITEM
    rev = S.run_item(dict(ITEM, 発話=ITEM["発話"][::-1]))
    assert rev["行"][0] == res["行"][1] and rev["行"][1] == res["行"][0]


def test_score_counts_and_dedup():
    res = S.run_item(ITEM)
    out = S.score([res, copy.deepcopy(res)], KEYS, {"X": ITEM})
    assert out["会話の数"] == 1 and out["重なって捨てた数"] == 1
    cue = out["宛先"][S.CUE]
    assert cue["決められる"] == dict(正答=1, 別の候補=0, 保留=0) and cue["決められない"] == dict(保留=1, 誤確定=0)
    assert out["宛先"][S.BASELINES[0]]["決められる"]["保留"] == 1 and out["宛先"][S.BASELINES[1]]["決められない"]["誤確定"] == 1
    ask = out["聞き返し"]
    assert ask["必要だった件"] == 1 and ask["聞いた件"] == 1 and ask["聞かずに確定した件"] == 0 and ask["必要でないのに聞いた件"] == 0
    assert ask["返答の後"]["決められる"]["正答"] == 1 and ask["返答の後"]["決められない"]["保留"] == 1
    assert S.DIARY not in out["用件"]
    assert "草取り" not in str(out) and "R1" not in str(out)


def test_different_results_for_same_id_stop():
    res = S.run_item(ITEM)
    other = copy.deepcopy(res)
    other["行"][0]["番号"] = "別"
    with pytest.raises(AssertionError):
        S.dedup([res, other])


def test_resume_keys_on_id_and_material_version():
    res = S.run_item(ITEM)
    assert S.is_done(ITEM, [res]) is True
    assert S.is_done(dict(ITEM, ID="Y"), [res]) is False
    changed = copy.deepcopy(ITEM)
    changed["発話"][0]["文"] = "西の続きで草も抜いた。"
    with pytest.raises(AssertionError):
        S.is_done(changed, [res])
    with pytest.raises(AssertionError):
        S.score([res], KEYS, {"X": changed})
    assert S.fingerprint(ITEM) == S.fingerprint(dict(reversed(list(ITEM.items()))))


def test_none_label_counted_apart_and_old_counts_unchanged():
    res = [S.run_item(ITEM)]
    old = S.score(res, KEYS, {"X": ITEM})
    assert all(S.NONE not in t for t in old["宛先"].values())
    assert S.NONE not in old["聞き返し"]["返答の後"] and "該当なしの件" not in old["聞き返し"]
    keys = copy.deepcopy(KEYS)
    keys["X"]["X.02"]["宛先"] = S.NONE
    new = S.score(res, keys, {"X": ITEM})
    for m, t in new["宛先"].items():
        a, b = t[S.NONE], old["宛先"][m]["決められない"]
        assert a["結ばなかった"] == b["保留"] and a["誤確定"] == b["誤確定"]
        assert t["決められない"] == dict(保留=0, 誤確定=0)
        assert t["決められる"] == old["宛先"][m]["決められる"]
    q = new["聞き返し"]
    assert q["該当なしの件"] == 1 and q["必要だった件"] == 0
    assert q["該当なしで聞いた件"] == old["聞き返し"]["聞いた件"]


def test_split_by_tail_and_groups():
    other = copy.deepcopy(ITEM)
    other["ID"] = "Y"
    other["記録"][1]["文"] = "西の草取りで鎌を使います。"
    res = [S.run_item(ITEM), S.run_item(other)]
    items = {"X": ITEM, "Y": other}
    keys = dict(KEYS, Y=KEYS["X"])
    assert S.tail_group(ITEM) == "末尾一致" and S.tail_group(other) == "末尾不一致"
    assert S.tail_group(dict(記録=ITEM["記録"][:1])) is None
    out = S.score_split(res, keys, items, {"X": "揃っている", "Y": "揃っていない"})
    assert out["採点の版"] == S.SCORE_VERSION
    assert out["全体"] == S.score(res, keys, items)
    assert set(out["機械の末尾"]) == {"末尾一致", "末尾不一致"} and set(out["人の判定"]) == {"揃っている", "揃っていない"}
    assert out["機械の末尾"]["末尾一致"] == S.score(res[:1], keys, items)
    assert "人の判定" not in S.score_split(res, keys, items)


def test_reply_reference_reads_each_reply_alone_and_scores_pairs():
    res = S.reply_reference(ITEM, fake_parse)
    assert res["版"] == S.REPLY_REF_VERSION and [r["返答"] for r in res["行"]] == ["X.02.A", "X.02.B"]
    for row in res["行"]:
        alone = S.read_record(ITEM, next(a["文"] for u in ITEM["発話"] for a in u.get("返答", []) if a["番号"] == row["返答"]))
        for m in A.METHODS2:
            assert row["宛先"][m] == alone[m]
        assert row["宛先"][S.DIARY]["選んだ"] != S.SKIP
    assert S.reply_reference(ITEM)["行"][0]["宛先"][S.DIARY]["選んだ"] == S.SKIP
    out = S.score_reply_reference([res], KEYS, {"X": ITEM})
    assert out["対の分母"] == 1
    base = out["方式"]
    assert base["いつも保留"]["決まる"]["保留"] == 1 and base["いつも保留"]["対"] == 0
    assert base["いつも候補1"]["決まる"]["逆側"] == 1 and base["いつも候補1"]["決まらない"]["誤確定"] == 1
    cue = base[A.METHODS2[2]]
    want = res["行"][0]["宛先"][A.METHODS2[2]]["選んだ"] == "R2" and res["行"][1]["宛先"][A.METHODS2[2]]["選んだ"] == S.HOLD
    assert cue["対"] == int(want)
