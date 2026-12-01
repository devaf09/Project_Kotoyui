"""I49zzzz: 対象に掛かる述語と後ろの言い方から状態を学ぶ（作り物で確かめる）。"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import i49zzzz_target_verb as T  # noqa: E402

# 「X を V1 て、Y を V2 ている」の形。X の状態は V1 の後ろ、Y の状態は V2 の後ろで決まる。
TAILS = {"完了": [("終える", "VERB", "compound"), ("た", "AUX", "aux")], "進行中": [("て", "SCONJ", "mark"), ("いる", "AUX", "aux")], "中断": [("途中", "NOUN", "obl"), ("で", "ADP", "case"), ("止める", "VERB", "compound"), ("た", "AUX", "aux")]}


def clause(n0, noun, verb, state, head_of_verb):
    """→ 語の並び（番号は n0 から）。名詞 → を → 述語 → 後ろの言い方。"""
    toks = [(n0, noun, "NOUN", n0 + 2, "obj", noun), (n0 + 1, "を", "ADP", n0, "case", "を"), (n0 + 2, verb, "VERB", head_of_verb, "advcl" if head_of_verb else "ROOT", verb)]
    k = n0 + 3
    for lem, pos, dep in TAILS[state]:
        toks.append((k, lem, pos, n0 + 2, dep, lem))
        k += 1
    return toks


def two(nx, vx, sx, ny, vy, sy):
    first = clause(1, nx, vx, sx, 0)
    n1 = len(first) + 2
    second = clause(n1, ny, vy, sy, 0)
    first = [t if t[0] != 3 else (t[0], t[1], t[2], n1 + 2, "advcl", t[5]) for t in first]          # 前の節の述語は、後ろの節の述語に掛かる
    comma = [(len(first) + 1, "、", "PUNCT", n1 + 2, "punct", "、")]
    return first + comma + second + [(len(first) + len(second) + 2, "。", "PUNCT", n1 + 2, "punct", "。")]


def row(i, topic, toks, target, state):
    expr = [t for t in toks if t[2] != "PUNCT"]
    tt = T.target_tokens(toks, target)
    head = T.clause_head(toks, tt[0])
    mine = [t for t in toks if T.clause_head(toks, t) is head and t[1] != target and t[1] != "を" and t[2] != "PUNCT"]
    return dict(ID=i, 題材=topic, 文="".join(t[5] for t in toks), 照会対象=target, 状態=state, 人の言い方="".join(t[5] for t in mine), 節位置="", 文の語=toks, 言い方の語=mine, _e=expr)


def world():
    tr, ev = [], []
    for k, (a, b, va, vb) in enumerate((("畑", "柵", "耕す", "塗る"), ("舟", "網", "漕ぐ", "繕う"), ("窯", "壺", "焚く", "磨く"))):
        for sx, sy in (("完了", "進行中"), ("中断", "完了"), ("進行中", "中断")):
            s = two(a, va, sx, b, vb, sy)
            tr += [row(f"t{k}{sx}a", f"学{k}", s, a, sx), row(f"t{k}{sx}b", f"学{k}", s, b, sy)]
    for k, (a, b, va, vb) in enumerate((("橋", "門", "直す", "閉める"), ("井戸", "樽", "掘る", "洗う"))):
        s = two(a, va, "中断", b, vb, "完了")
        sw = two(b, va, "中断", a, vb, "完了")                                                      # 対象名を入れ替えた文
        ev += [row(f"e{k}1", f"評{k}", s, a, "中断"), row(f"e{k}2", f"評{k}", s, b, "完了"), row(f"e{k}3", f"評{k}", sw, b, "中断"), row(f"e{k}4", f"評{k}", sw, a, "完了")]
    return tr, ev


def test_table_reads_and_marks_no_clue_and_tie():
    tab = T.Table([(["終える", "た"], "完了"), (["て", "いる"], "進行中"), (["止める", "た"], "中断")])
    assert tab.read(["て", "いる", "直す"]) == ("進行中", 2)
    assert tab.read(["直す"]) == (T.NO_CLUE, 0)
    assert tab.read(["た"])[0] == T.TIE                                                           # 「た」だけでは、完了と中断を分けられない
    assert T.Table([(["x"], "完了"), (["x"], "中断")]).read(["x"])[0] == T.TIE


def test_b_follows_target_and_swaps():
    tr, ev = world()
    res = T.measure(tr, ev)
    A, B, W = (res["条件ごと"][k] for k in T.CONDS[:3])
    assert A["全部"]["当たり"] == 8 and B["全部"]["当たり"] == 8
    assert res["B の分け"]["述語が合う"] == 8 and res["B の分け"]["手掛かりを落としていない"] == 8 and res["B の分け"]["A当たり_B外れ"] == 0
    assert B["題材の全部の照会が当たり"] == "2 / 2" and B["文の中の 2 照会が両方当たり"] == "4 / 4"
    assert W["文の中の 2 照会が両方当たり"] == "0 / 4"                                             # 文全体は、同じ文の 2 照会を同じに読む
    assert len(res["行ごと"]) == 8 and all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "井戸", "直す", "掘る"))


def test_extract_reports_missing_target():
    tr, _ = world()
    b = T.extract(tr[0]["文の語"], "無い物")
    assert b["対象が見つかった"] is False and T.Table([(["た"], "完了")]).read(T.feats(b["言い方"]))[0] == T.NO_CLUE


def test_runner_join(tmp_path):
    import i49zzzz_target_verb_run as RUN
    (tmp_path / "g.tsv").write_text("ID\t節位置\t述語と後続表現\t状態\nx1\t1\t耕した\t完了\n", encoding="utf-8")
    (tmp_path / "t.tsv").write_text("ID\t題材\t文\t照会対象\nx1\tA\t畑を耕した。\t畑\n", encoding="utf-8")
    r = RUN.join(RUN.read_tsv(str(tmp_path / "t.tsv")), RUN.read_tsv(str(tmp_path / "g.tsv")))
    assert r == [dict(ID="x1", 題材="A", 文="畑を耕した。", 照会対象="畑", 状態="完了", 人の言い方="耕した", 節位置="1")]


def test_target_found_by_string_position_even_when_tagged_as_verb():
    # 「点検」が動詞と付けられても、文字の並びの位置で照会対象の語に成る。述語は、その語が掛かる先
    toks = [(1, "点検", "VERB", 3, "obj", "点検"), (2, "を", "ADP", 1, "case", "を"), (3, "終える", "VERB", 0, "ROOT", "終え"), (4, "た", "AUX", 3, "aux", "た")]
    b = T.extract(toks, "点検")
    assert b["対象が見つかった"] and b["述語"] == "終え" and T.feats(b["言い方"]) == ["終える", "た"]


def test_groups_follow_id_order():
    tr, ev = world()
    for r in ev:                                                                                   # 題材の名前の順と、ID の順を逆にする
        r["題材"] = {"評0": "乙", "評1": "甲"}[r["題材"]]
    res = T.measure(tr, ev)
    assert [x["題材の番号"] for x in res["行ごと"]][:4] == [0, 0, 0, 0]
