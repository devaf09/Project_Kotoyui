"""I49zzzy: 状態の言い換えを語で読む（作り物で確かめる）。"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import numpy as np  # noqa: E402

import i49zzzy_state_words as Y  # noqa: E402

# 状態は用言に出る。題材は名詞に出る。評価の文は、学びに無い題材の名詞と、同じ状態の用言を使う。
PREDS = {"完了": ("終える", "済む"), "中断": ("止める", "休む"), "進行中": ("続ける", "進む")}
TOPICS = ("畑", "舟", "窯", "橋")


def row(topic, state, k):
    v = PREDS[state][k]
    return (topic, f"{topic}を{v}", state), [(topic, "NOUN"), ("を", "ADP"), (v, "VERB")]


def world():
    tr = [row(t, s, i % 2) for i, t in enumerate(TOPICS[:3]) for s in PREDS]
    ev = [row(TOPICS[3], s, k) for s in PREDS for k in (0, 1)]
    return [r for r, _ in tr], [u for _, u in tr], [r for r, _ in ev], [u for _, u in ev]


def attr_of(key):
    for i, (s, vs) in enumerate(PREDS.items()):
        if key[0] in vs:
            v = np.zeros(6, dtype=np.float32)
            v[i] = 1.0
            return v
    if key[0] in TOPICS:
        v = np.zeros(6, dtype=np.float32)
        v[3] = 1.0
        return v
    return None


def test_words_read_states_that_characters_miss():
    tr, tr_t, ev, ev_t = world()
    res = Y.measure(tr, tr_t, ev, ev_t, attr_of)
    by = {(r["読み方"], r["当て方"], r["切り方"]): r for r in res["まとめ"]}
    assert by[("見出し語・用言と付く語", "群の真ん中", Y.CUTS[1])]["当たり"] == 6
    assert by[("属性", "一番近い行", Y.CUTS[1])]["当たり"] == 6
    assert by[("属性を入れ替えた", "一番近い行", Y.CUTS[1])]["当たり"] < 6
    assert by[("見出し語・用言と付く語", "群の真ん中", Y.CUTS[1])]["確かめの世界の当たり"] < 6
    assert by[("見出し語・全部の語", "一番近い行", Y.CUTS[1])]["手掛かりの無かった行"] == 0     # 「を」が重なる
    assert len(res["行ごと"]) == 6 and all(w not in json.dumps(res, ensure_ascii=False) for vs in PREDS.values() for w in vs)


def test_topic_words_are_dropped_and_add_is_separate():
    tr, tr_t, ev, ev_t = world()
    assert Y.topic_words(tr, tr_t) >= set(TOPICS[:3]) and "を" not in Y.topic_words(tr, tr_t)
    res = Y.measure(tr[:6], tr_t[:6], ev, ev_t, None, tr[6:], tr_t[6:])
    assert {r["学び"] for r in res["まとめ"]} == {"元の例だけ", "言い換えを足す"} and not any(r["読み方"].startswith("属性") for r in res["まとめ"])


def test_conllu_reader_keeps_function_words(tmp_path):
    p = tmp_path / "a.conllu"
    p.write_text("# sent_id = t.tsv|0\n1\t畑\t畑\tNOUN\t_\t_\t3\tobj\t_\t_\n2\tを\tを\tADP\t_\t_\t1\tcase\t_\t_\n3\t止めた\t止める\tVERB\t_\t_\t0\tROOT\t_\t_\n4\t。\t。\tPUNCT\t_\t_\t3\tpunct\t_\t_\n\n", encoding="utf-8")
    assert Y.read_conllu(str(p)) == {"t.tsv|0": [("畑", "NOUN"), ("を", "ADP"), ("止める", "VERB")]}
