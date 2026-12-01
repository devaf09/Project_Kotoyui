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


# ---- 段 2: 語の順と掛かり方 ----
import i49zzzy_state_order as O  # noqa: E402


def sent(words):
    """words = [(見出し語, UPOS, 掛かる先, 掛かり方)]（番号は並びの順、1 始まり）。"""
    return [(i + 1, w, u, h, d, w) for i, (w, u, h, d) in enumerate(words)]


def mk(topic, target, state, words):
    return {"題材": topic, "対象": target, "文": "".join(w for w, _, _, _ in words), "状態": state, "語": sent(words), "対": ""}


def order_world():
    # 完了 = 述語 + た、進行中 = 述語 + て + いる、未完の中断 = 述語 + て + いる + ない … 語の数えでは「て・いる」が重なる
    done = lambda t, n, v: mk(t, n, "完了", [(n, "NOUN", 3, "obj"), ("を", "ADP", 1, "case"), (v, "VERB", 0, "ROOT"), ("た", "AUX", 3, "aux")])
    going = lambda t, n, v: mk(t, n, "進行中", [(n, "NOUN", 3, "obj"), ("を", "ADP", 1, "case"), (v, "VERB", 0, "ROOT"), ("て", "SCONJ", 3, "mark"), ("いる", "AUX", 3, "aux")])
    tr = [f(t, n, v) for f in (done, going) for t, n, v in (("a", "畑", "耕す"), ("b", "舟", "塗る"), ("c", "窯", "焚く"))]
    ev = [done("d", "橋", "直す"), going("d", "橋", "直す")]
    return tr, ev


def test_chain_reads_state_when_verbs_and_nouns_are_new():
    tr, ev = order_world()
    res = O.measure(tr, ev)
    by = {r["読み方"]: r for r in res["まとめ"]}
    assert by["述語と後ろに付く語"]["当たり"] == 2 and by["述語と後ろに付く語"]["同点の行"] == 0
    assert by["見出し語・全部の語"]["当たり"] == 2                      # ここでは「た」「て・いる」の数えでも読める
    assert res["学びに無い語の割合"] > 0 and len(res["行ごと"]) == 2
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("耕す", "直す", "橋"))


def test_target_read_separates_role_swapped_pair():
    # 「A をやめて B に入った / B をやめて A に戻った」: 語はほぼ同じで、A の状態が逆
    def s(first, second, state, target):
        return mk("x", target, state, [(first, "NOUN", 3, "obj"), ("を", "ADP", 1, "case"), ("やめる", "VERB", 7, "advcl"), ("て", "SCONJ", 3, "mark"),
                                       (second, "NOUN", 7, "obl"), ("に", "ADP", 5, "case"), ("入る", "VERB", 0, "ROOT"), ("た", "AUX", 7, "aux")])
    tr = [s("畑", "昼", "中断", "畑"), s("昼", "舟", "進行中", "舟"), s("窯", "茶", "中断", "窯"), s("茶", "橋", "進行中", "橋")]
    pair = [("p1", s("点検", "休憩", "中断", "点検"), s("休憩", "点検", "進行中", "点検"))]
    by = {r["読み方"]: r for r in O.measure_pairs(tr, pair)}
    assert by["対象に掛かる述語"]["両方当たり"] == 1 and by["対象に掛かる述語"]["対象が見つからない文"] == 0
    assert by["述語と後ろに付く語"]["同じ状態と読んだ対"] == 1          # 対象を見ない読み方は、2 文を同じに読む
    assert O.target_preds(pair[0][1]["語"], "点検") == {3} and O.target_preds(pair[0][2]["語"], "点検") == {7}


def test_order_runner_reads_tables(tmp_path):
    import i49zzzy_state_words_run as RUN
    tr, ev = order_world()
    def table(path, rows, pair=False):
        head = "対ID\t照会対象\t文\t状態\n" if pair else "題材\t対象\t文\t状態\n"
        path.write_text(head + "".join(f"{('p1' if pair else r['題材'])}\t{r['対象']}\t{r['文']}\t{r['状態']}\n" for r in rows), encoding="utf-8")
    table(tmp_path / "tr.tsv", tr)
    table(tmp_path / "pr.tsv", ev, pair=True)
    with open(tmp_path / "x.conllu", "w", encoding="utf-8") as f:
        for name, rows in (("tr.tsv", tr), ("pr.tsv", ev)):
            for i, r in enumerate(rows):
                f.write(f"# sent_id = {name}|{i}\n" + "".join(f"{t[0]}\t{t[5]}\t{t[1]}\t{t[2]}\t_\t_\t{t[3]}\t{t[4]}\t_\t_\n" for t in r["語"]) + "\n")
    sents = O.read_conllu(str(tmp_path / "x.conllu"))
    rows, missing = RUN.load_full([str(tmp_path / "pr.tsv")], sents)
    assert missing == 0 and rows[0]["対"] == "p1" and rows[0]["対象"] == "橋" and rows[0]["語"][2][1] == "直す"
