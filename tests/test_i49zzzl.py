"""I49zzzl: 語で場面の 2 択を選ぶ（作り物の conllu で確かめる）。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzl_word_scene as L  # noqa: E402


def _conllu(path, sents):
    """sents: {sent_id: [(語, 見出し語, UPOS)]}"""
    with open(path, "w", encoding="utf-8") as f:
        for sid, toks in sents.items():
            f.write(f"# sent_id = {sid}\n")
            for i, (w, lem, pos) in enumerate(toks, 1):
                f.write("\t".join([str(i), w, lem, pos, "_", "_", "0", "_", "_", "_"]) + "\n")
            f.write("\n")


def test_read_conllu_quotes(tmp_path):
    p = str(tmp_path / "a.conllu")
    _conllu(p, {"1|履歴|1": [("「", "「", "PUNCT"), ("庭", "庭", "NOUN"), ("に", "に", "ADP"), ("」", "」", "PUNCT"), ("部屋", "部屋", "NOUN"), ("残っ", "残る", "VERB")]})
    t = L.read_conllu(p)["1|履歴|1"]
    assert t == [("庭", "NOUN", True), ("部屋", "NOUN", False), ("残る", "VERB", False)]
    assert L.pick(t, "かぎの外") == [("部屋", "NOUN", False), ("残る", "VERB", False)]
    assert L.pick([("庭", "NOUN", True)], "かぎの外") == [("庭", "NOUN", True)]     # 外に語が無ければ全部


def _q(i, flip):
    line = {"人物": "-", "場所": "-", "物": "-", "目標": "-", "切れ目": False, "文": ""}
    return dict(問=str(i), 条件="言うだけ", 履歴=[dict(line)] * 3, 候補=dict(A=dict(line), B=dict(line)), 正解="B" if flip else "A")


def test_mention_only_world():
    """今の場面は部屋。合図の行が、かぎの中で庭を口にして、地の文で部屋に残る。かぎの外を鍵にすると当たる。"""
    qs, S = [], {}
    for i in range(10):
        flip = i % 2 == 1
        qs.append(_q(i, flip))
        room, garden = [(f"部屋{i}", "NOUN", False), ("読む", "VERB", False)], [(f"庭{i}", "NOUN", False), ("植える", "VERB", False)]
        S[(str(i), "履歴", 1)], S[(str(i), "履歴", 2)] = garden, room
        S[(str(i), "履歴", 3)] = [(f"庭{i}", "NOUN", True), ("植える", "VERB", True), (f"部屋{i}", "NOUN", False)]
        S[(str(i), "候補B" if flip else "候補A", 0)], S[(str(i), "候補A" if flip else "候補B", 0)] = room, garden
    r = L.measure(qs, lambda q, role, row: S[(q, role, row)])
    assert r["読み方"]["束を引く・見出し語・かぎの外"]["当たり"] == 1.0
    assert r["読み方"]["束を引く・見出し語・全部の語"]["当たり"] == 0.0        # 口にした語の方が多いので、庭の行を引く
    assert r["読み方"]["前の行だけ・属性・全部の語"]["同点"] == 10             # 属性を渡さなければ、全部同点


def test_attr_bridges_different_words():
    """見出し語は違うが属性が同じ語: 属性なら合う。"""
    attr = {("犬", "NOUN"): [1, 0], ("猫", "NOUN"): [1, 0], ("石", "NOUN"): [0, 1]}
    rep = L.Rep(lambda k: attr.get(k))
    a, b, c = rep.of([("犬", "NOUN", False)]), rep.of([("猫", "NOUN", False)]), rep.of([("石", "NOUN", False)])
    assert L.near(a, b, "見出し語") == 0.0 and abs(L.near(a, b, "属性") - 1.0) < 1e-6 and L.near(a, c, "属性") == 0.0
    assert abs(L.near(a, b, "両方") - 0.5) < 1e-6
