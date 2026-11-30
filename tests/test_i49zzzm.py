"""I49zzzm: 名詞の使われ方から、後にも残るかを数えから学ぶ（作り物の文で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzm_stay as M  # noqa: E402


def sent(noun, part, verb):
    """「noun part verb」の 3 語の文。"""
    return [(1, noun, noun, "NOUN", 3, "obl"), (2, part, part, "ADP", 1, "case"), (3, verb, verb, "VERB", 0, "root")]


def test_uses():
    assert M.uses(sent("庭", "へ", "行く")) == [("庭", "行く", "へ")]
    assert M.uses([(1, "庭", "庭", "NOUN", 0, "root")]) == [("庭", None, None)]


def _world(n=60):
    """「X へ 行く」の後は X が続く。「X を 思う」の後は X が出ない。"""
    out = []
    for i in range(n):
        x, y = f"所{i}", f"外{i}"
        out += [(1, None, sent(x, "へ", "行く")), (1, None, sent(x, "で", "休む")), (1, None, sent(y, "を", "思う")), (1, None, sent(f"他{i}", "で", "休む"))]
    return out


def test_learn_and_weight():
    cnt = M.learn(_world())
    assert cnt[("組", "行く", "へ")][0] == 60 and cnt[("組", "行く", "へ")][1] == 60
    assert cnt[("組", "思う", "を")][1] == 0
    assert M.weight(cnt, "行く", "へ") > 1.5 > 0.5 > M.weight(cnt, "思う", "を")
    assert abs(M.weight(cnt, None, None) - 1.0) < 1e-9
    w = M.weight(cnt, "知らない語", "へ")                        # 見た事の無い係る先は、助詞の段に寄る
    assert abs(w - M.rate(cnt, None, "へ") / M.rate(cnt, None, None)) < 0.2


def test_doc_boundary_and_shift():
    two = [(1, None, sent("庭", "へ", "行く")), (2, None, sent("庭", "で", "休む"))]
    assert M.learn(two) == {}                                 # 作品をまたぐ組は数えない
    flat = M.learn(_world(), shift=7)                         # 確かめ: 遠い文を見ると、残る割合はどの使われ方でもほぼ 0
    assert flat[("組", "行く", "へ")][1] == 0


def test_measure_mention_world():
    """合図の行が「外 を 思う」と「所 で 休む」の両方を含む。重みを掛けると、所の場面を引く。"""
    cnt = M.learn(_world())
    qs, S = [], {}
    line = {"文": ""}
    for i in range(10):
        flip = i % 2 == 1
        qs.append(dict(問=str(i), 条件="言うだけ", 履歴=[line] * 3, 候補=dict(A=line, B=line), 正解="B" if flip else "A"))
        here, there = sent(f"室{i}", "で", "休む"), sent(f"野{i}", "で", "休む")
        cue = sent(f"野{i}", "を", "思う") + [(4, f"野{i}", f"野{i}", "NOUN", 6, "obl"), (5, "を", "を", "ADP", 4, "case"), (6, "思う", "思う", "VERB", 0, "root"),
                                             (7, f"室{i}", f"室{i}", "NOUN", 9, "obl"), (8, "へ", "へ", "ADP", 7, "case"), (9, "行く", "行く", "VERB", 0, "root")]
        S[(str(i), "履歴", 1)], S[(str(i), "履歴", 2)], S[(str(i), "履歴", 3)] = there, here, cue
        S[(str(i), "候補B" if flip else "候補A", 0)], S[(str(i), "候補A" if flip else "候補B", 0)] = here, there
    r = M.measure(qs, lambda q, role, row: S[(q, role, row)], cnt, powers=(0.0, 2.0))
    assert r["読み方"]["束を引く・重み 0"]["当たり"] == 0.0     # 口にした語の方が多いので、野の行を引く
    assert r["読み方"]["束を引く・重み 2"]["当たり"] == 1.0
