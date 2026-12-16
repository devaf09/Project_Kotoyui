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


def test_run_with_empty_parse_keeps_shape():
    out = O.run(lambda s, sents=False: [])
    assert "止まった" in out and O.lines_of(out)
