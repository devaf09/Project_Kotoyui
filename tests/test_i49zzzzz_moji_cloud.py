"""文字の雲 v0.1 の確かめ（小さい波で速く。乱数なし）。308 節の読みの骨組みが、小さい設定でも同じ向きに出る事。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_moji_cloud as C  # noqa: E402

W = C.Waves(512)


def _rate(ask, exs):
    return sum(ask(*e) == C.rule(*e) for e in exs) / len(exs)


def test_rule_and_generator_are_fixed():
    assert C.rule("あいうえ", C.PLUS, "かきくけ") == "あいうえかきくけ" and C.rule("あいうえ", C.MINUS, "かうくけ") == "あいえかくけ"
    a = C.gen("確かめ", C.MINUS, 20)
    assert a == C.gen("確かめ", C.MINUS, 20) and all(len(set(l) & set(r)) == 1 and len(set(l + r)) == 7 for l, _, r in a)
    assert not set(C.gen("確かめ", C.MINUS, 20, avoid=a)) & set(a)


def test_wave_keeps_order_and_reads_back():
    assert W.read(C.whole_answer(W, "なにぬねの")) == "なにぬねの"


def test_whole_cloud_fit_learns_plus_for_unseen_strings_but_cannot_stop_at_a_new_length():
    tr = C.gen("学習/＋", C.PLUS, 400)
    cloud = C.whole_learn_fit(W, tr, bind=True)
    assert _rate(lambda *e: C.whole_ask(W, cloud, *e, True), C.gen("試し/＋", C.PLUS, 30, avoid=tr)) > 0.9
    assert _rate(lambda *e: C.whole_ask(W, cloud, *e, True), C.gen("試し/＋/43", C.PLUS, 30, 4, 3)) < 0.2


def test_step_cloud_with_bound_symbol_follows_both_rules_at_new_lengths():
    tr = C.gen("学習/＋", C.PLUS, 150) + C.gen("学習/ー", C.MINUS, 150)
    cloud = C.step_learn(W, tr, bind=True)
    for op in C.OPS:
        assert _rate(lambda *e: C.step_ask(W, cloud, *e, True)[0], C.gen(f"試し/{op}/66", op, 30, 6, 6)) > 0.9
    assert _rate(lambda *e: C.step_ask(W, cloud, *e, True)[0], C.gen("試し/ー/共通2", C.MINUS, 30, shared=2)) > 0.9


def test_step_cloud_with_added_symbol_skips_repeated_letters_under_plus():
    tr = C.gen("学習/＋", C.PLUS, 150) + C.gen("学習/ー", C.MINUS, 150)
    cloud = C.step_learn(W, tr, bind=False)
    rep = [e for e in C.gen("試し/＋/88", C.PLUS, 60, 8, 8) if len(set(e[0] + e[2])) < 16]
    assert rep and _rate(lambda *e: C.step_ask(W, cloud, *e, False)[0], rep) < 0.3
