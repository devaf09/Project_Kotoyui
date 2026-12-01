"""I49zzzx: 語板の属性で、場面の切れ目を拾えるか（作り物の話し合いで確かめる）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import numpy as np  # noqa: E402

import i49zzzx_attr_cut as X  # noqa: E402

# 話題ごとに語が 4 つ。同じ話題の語は、属性の向きが近い。発話は語を 1 つだけ言う（同じ語は続かない）ので、見出し語は重ならず、属性だけが話題を教える。
TOPICS = {"海": ("波", "砂", "貝", "舟"), "山": ("峠", "尾根", "頂", "沢"), "町": ("市場", "広場", "路地", "橋")}
AXIS = {t: i for i, t in enumerate(TOPICS)}


def attr_of(key):
    for t, ws in TOPICS.items():
        if key[0] in ws:
            v = np.zeros(8, dtype=np.float32)
            v[AXIS[t]] = 1.0
            v[3 + ws.index(key[0])] = 0.3
            return v
    return None


def talk(order, n=8):
    dlg, toks = [], []
    for t in order:
        for i in range(n):
            w = TOPICS[t][i % 4]
            dlg.append((t, f"{w}の話"))
            toks.append([(w, "NOUN", False)])
    return dlg, toks, ["AB"[i % 2] for i in range(len(dlg))]


def world():
    T = [talk(o) for o in (["海", "山", "町", "海", "町", "山"], ["山", "町", "海", "山", "海", "町"])]
    return [d for d, _, _ in T], [t for _, t, _ in T], [s for _, _, s in T]


def test_attributes_find_cuts_when_words_do_not_repeat():
    D, toks, SP = world()
    reps, stat = X.utter_reps(D, toks, attr_of)
    assert stat["属性の有る語の種類"] == 12 and stat["内容語の無い発話"] == 0
    by = {(r["読み方"], r["幅"]): r for r in X.boundary(D, SP, reps, widths=(1, 3))}
    assert by[("属性", 1)]["分けられる割合"] > 0.95 and by[("属性", 1)]["同じ対話・同じ話し手の交代の中で"] > 0.95
    assert by[("見出し語", 1)]["分けられる割合"] == 0.5                                   # 隣の発話は語が違うので、見出し語は何も言えない
    assert abs(by[("属性を入れ替えた", 3)]["分けられる割合"] - 0.5) < by[("属性", 3)]["分けられる割合"] - 0.5
    assert by[("属性", 1)]["切れ目"] == 10 and by[("属性", 1)]["途中"] == 2 * 47 - 10


def test_next_pairs_and_runner_hide_text():
    import json
    import i49zzzx_attr_cut_run as RUN
    D, toks, SP = world()
    res = RUN.run(D, SP, toks, attr_of)
    m = res["先を予測する二択"][0]["種類ごと"]["同じ話題の続き"]
    assert m["対"] >= 2 and m["読み方"]["属性"]["問いごとの当たり"] == 1.0 and m["読み方"]["属性"]["対の両方当たり"] == 1.0
    assert all(w not in json.dumps(res, ensure_ascii=False) for ws in TOPICS.values() for w in ws)
