"""確認の結末を残す観測の道具の形のテスト（空の解析と、手で組んだ読みだけ）。"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_outcome_run as U  # noqa: E402

H = U.H
FAKE = {
    H.REC18: dict(物=None, 先="鞄", 日=18, 実行=True, 否定=[], 主な述語="入れる"),
    H.REC20: dict(物=None, 先="鞄", 日=20, 実行=True, 否定=[], 主な述語="入れる"),
    "消しゴムを入れたよ": dict(物="消しゴム", 実行=True, 否定=[], 主な述語="入れる"),
    "20日、消しゴムを鞄に入れたよ": dict(物="消しゴム", 先="鞄", 日=20, 実行=True, 否定=[], 主な述語="入れる"),
    "消しゴムは入れていないよ": dict(物="消しゴム", 実行=False, 否定=["ない"], 主な述語="入れる"),
    "覚えていない": dict(実行=False, 否定=["ない"], 主な述語="覚える"),
    "消しゴムだよ": dict(),   # 主な述語も値も読めない時の形
}


def _parse(monkeypatch):
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    return lambda s, sents=False: FAKE.get(s, [])


def _rec(parse, name):
    r = H.play(parse, name, U.SCENES[name], {}, H.MODES[U.MODE], U.FIT)
    return U.record(r), r


def test_fixed():
    assert len(U.SCENES) == 15 and U.KINDS == ("埋まった", "否定", "知らない", "読めなかった", "その他") and U.FIT == "す＋せ" and U.MODE == "履歴なし"
    keys = {U.key_of(s) + s["手順"][-2][1] for s in U.SCENES.values()}
    assert len(keys) == 15
    assert all(s["手順"][-2][0] == "返事" and s["手順"][-1][0] == "問い" for s in U.SCENES.values())


def test_record_kinds_and_rows(monkeypatch):
    parse = _parse(monkeypatch)
    a, _ = _rec(parse, "01 肯定・物だけ")
    k = a["残す物"]
    assert k["返事の結果"] == "埋まった" and k["行の数"] == [1, 1] and k["聞いた行"]["前"]["足りない"] == ["物"] and k["聞いた行"]["後"]["足りない"] == []
    assert k["行った事"]["聞いた点"] == "物" and k["足された行"] == [] and k["宛先が合わない"] is None
    d, _ = _rec(parse, "03 肯定・別の日を述べる")
    k = d["残す物"]
    assert k["返事の結果"] == "埋まった" and k["行の数"] == [1, 2] and k["宛先が合わない"] == ["日"] and k["聞いた行"]["後"]["足りない"] == ["物"] and len(k["足された行"]) == 1
    n, _ = _rec(parse, "10 否定・物だけ")
    assert n["残す物"]["返事の結果"] == "否定" and n["残す物"]["行の数"] == [1, 2] and n["残す物"]["聞いた行"]["後"]["足りない"] == ["物"]
    u, _ = _rec(parse, "13 知らない・1 行")
    s, _ = _rec(parse, "15 短い返事")
    assert u["残す物"]["返事の結果"] == "知らない" and s["残す物"]["返事の結果"] == "読めなかった"
    assert U.ending(u["残す物"]) == U.ending(s["残す物"]) != U.ending(a["残す物"])


def test_no_values_kept_and_tally(monkeypatch):
    parse = _parse(monkeypatch)
    log = {}
    for name in ("01 肯定・物だけ", "03 肯定・別の日を述べる", "10 否定・物だけ", "13 知らない・1 行", "15 短い返事"):
        r, _ = _rec(parse, name)
        r["持ち越した語"] = U.carried(r["残す物"], U.SCENES[name])
        log[name] = r
        text = json.dumps(r["残す物"], ensure_ascii=False, default=str)
        assert r["持ち越した語"] == [] and "消しゴム" not in text and "入れ" not in text
    t = U.tally(log)
    assert t["件数"] == 5 and t["未観測の種類"] == ["その他"] and len(t["結果ごと"]["埋まった"]) == 2 and t["埋まったの中の結末の種類の数"] == 2
    assert t["前後が同じで結果の語だけが違う組"] == [["13 知らない・1 行", "15 短い返事"]] and t["品や先の語を持ち越した場面"] == []
    assert U.carried(dict(x="消しゴム"), U.SCENES["01 肯定・物だけ"]) == ["消しゴム"]


def test_collect_does_not_change_replay(monkeypatch):
    parse = _parse(monkeypatch)
    one, p1 = U.collect(parse, {})
    two, p2 = U.collect(parse, {})
    assert list(one) == list(two) and all(p1[n]["問いごと"] == p2[n]["問いごと"] for n in p1)
