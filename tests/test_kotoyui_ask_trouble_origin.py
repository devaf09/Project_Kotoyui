"""行の値の由来の観測の道具の形のテスト（空の解析と、手で組んだ読みだけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_origin_run as O  # noqa: E402

H = O.H


def _fake():
    f = {H.REC18: dict(物=None, 先="鞄", 日=18, 実行=True, 否定=[], 主な述語="入れる")}
    for name, (kind, cond, text, way) in O.SCENES.items():
        d = dict(物="消しゴム", 実行=kind == "肯定", 否定=[] if kind == "肯定" else ["ない"], 主な述語="入れる")
        if cond != "補う":
            d.update(先="鞄", 日=18 if cond == "明示" else 20)
        f[text] = d
    return f


def test_scenes_fixed():
    assert len(O.SCENES) == 6 and len(O.PAIRS) == 2 and O.FIELDS == ("物", "先", "日")
    assert len({v[2] for v in O.SCENES.values()}) == 6


def test_origin_kinds():
    b = dict(物=None, 先="鞄", 日=18)
    o = O.origin("肯定", b, dict(物="消しゴム"), dict(物="消しゴム", 先="鞄", 日=18))
    assert [o[f]["由来"] for f in O.FIELDS] == ["返事から", "元の行から", "元の行から"]
    o = O.origin("肯定", b, dict(物="消しゴム", 先="鞄", 日=20), dict(物="消しゴム", 先="鞄", 日=18))
    assert o["先"]["由来"] == "両方（独立に合う）" and o["日"]["由来"].startswith("食い違い（返事の値は捨てられた）")
    o = O.origin("否定", b, dict(物="消しゴム"), dict(物="消しゴム", 先="鞄", 日=18))
    assert [o[f]["由来"] for f in O.FIELDS] == ["返事が述べた", "元の行から補った", "元の行から補った"]
    o = O.origin("否定", b, dict(物="消しゴム", 先="鞄", 日=20), dict(物="消しゴム", 先="鞄", 日=20))
    assert o["日"]["由来"] == "返事が述べた（元の行と違う）" and o["先"]["由来"] == "返事が述べた（元の行と同じ）"


def test_one_with_hand_reads(monkeypatch):
    fake = _fake()
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    parse = lambda s, sents=False: fake.get(s, [])  # noqa: E731
    a = O.one(parse, "肯定・別の日を明示", {})
    assert a["追えたか"] and a["別の日をかぶせた"] and a["由来"]["物"]["由来"] == "返事から" and a["履歴は日を見ずに書いた"]
    n = O.one(parse, "否定・別の日を明示", {})
    assert n["追えたか"] and not n["別の日をかぶせた"] and n["由来"]["日"]["由来"] == "返事が述べた（元の行と違う）" and all(n["元の行は保たれたか"].values())
    c = O.one(parse, "否定・会話から補う", {})
    assert c["由来"]["日"]["由来"] == "元の行から補った" and "答え" in c["後の口"]["値"]


def test_fit_before_merging(monkeypatch):
    fake = _fake()
    fake[H.REC20] = dict(物=None, 先="鞄", 日=20, 実行=True, 否定=[], 主な述語="入れる")
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    parse = lambda s, sents=False: fake.get(s, [])  # noqa: E731
    old = O.one(parse, "肯定・別の日を明示", {}, "旧")
    su = O.one(parse, "肯定・別の日を明示", {}, "すだけ")
    both = O.one(parse, "肯定・別の日を明示", {}, "す＋せ")
    assert old["合わない欄"] == ["日"] and old["別の日をかぶせた"] and not old["合わせずに別の行"]
    assert su["合わせずに別の行"] and not su["別の日をかぶせた"] and all(su["元の行は保たれたか"].values()) and su["履歴は日を見ずに書いた"]
    assert su["由来"]["日"]["由来"] == "返事が述べた（元の行と違う）" and len(su["後の行"]) == 2
    assert both["履歴"][-1]["宛先が合わない"] == ["日"] and not both["履歴は日を見ずに書いた"]
    same = O.one(parse, "肯定・会話から補う", {}, "す＋せ")
    assert same["見比べ"] == dict(先="記録に欠け", 日="記録に欠け") and not same["合わせずに別の行"] and "宛先が合わない" not in same["履歴"][-1]
    assert O.one(parse, "肯定・返事が全部明示", {}, "す＋せ")["見比べ"] == dict(先="同じ", 日="同じ")
    miss = dict(fake, **{"18日、消しゴムを鞄に入れたよ": dict(物="消しゴム", 実行=True, 否定=[], 主な述語="入れる")})
    assert not O.one(lambda s, sents=False: miss.get(s, []), "肯定・返事が全部明示", {})["追えたか"]


def test_near_shape_drops_only_differing_pending_rows(monkeypatch):
    fake = _fake()
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    parse = lambda s, sents=False: fake.get(s, [])  # noqa: E731
    a = O.one(parse, "肯定・別の日を明示", {}, "す＋せ", "履歴なし", False)["問い20"]
    b = O.one(parse, "肯定・別の日を明示", {}, "す＋せ", "履歴なし", True)["問い20"]
    assert a["答え"] == b["答え"] and a["印"] == b["印"] and a["表の行"] == b["表の行"]
    assert "記録に欠け" in a["形"] and "記録に欠け" not in b["形"] and b["絞る前の形"] == a["形"] and b["形に残す行"] != b["照らした行"]
    c = O.one(parse, "対照 否定・補わない", {}, "す＋せ", "履歴なし", True)["問い18"]
    assert c["形"] == c["絞る前の形"] and len(O.EXTRA) == 1
    d = O.one(parse, "肯定・会話から補う", {}, "す＋せ", "履歴なし", True)["問い18"]
    assert d["形"] == d["絞る前の形"]
    e = O.one(parse, "対照 否定・補わない", {}, "す＋せ", "履歴なし", True)["問い20"]
    assert [O.row_no(x) for x in e["形に残す行"]] == [2] and O.pending_kept(e) == [2] and e["受けられる行"] == []
    f = O.one(parse, "否定・会話から補う", {}, "す＋せ", "履歴なし", True)["問い18"]
    assert O.pending_kept(f) == [1, 2] and [x[0] for x in f["受けられる行"]] == [1]
    g = O.one(parse, "肯定・別の日を明示", {}, "す＋せ", "履歴なし", True)["問い18"]
    assert O.pending_kept(g) == [1] and [x[0] for x in g["受けられる行"]] == [1]


def test_run_with_empty_parse_keeps_shape():
    out = O.run(lambda s, sents=False: [])
    assert "止まった" in out and O.lines_of(out)
