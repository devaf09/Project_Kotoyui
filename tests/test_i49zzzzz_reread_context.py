"""I49zzzzz 段 8 の続き（掲示板 #158）の確かめ。資料は使わず、ここで作った小さい対だけ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_reread_context as C  # noqa: E402


def _pair():
    """問いの 2 行（2・5）だけを入れ替えた 2 版。返事 3・6 は同じ文。"""
    qa, qb = "台所の鍋はもう洗った？", "車庫の自転車はもう直した？"
    def conv(q2, q5):
        return [(1, "あ", "ちょっと聞いてもいい？"), (2, "あ", q2), (3, "い", "うん、もう済んだよ。"), (4, "あ", "そう。"),
                (5, "あ", q5), (6, "い", "それはまだ見てない。"), (7, "う", "車庫の自転車はどうなった？")]
    return conv(qa, qb), conv(qb, qa)


def test_situation_turn_is_previous_other_speaker():
    a, _ = _pair()
    assert C.situation_turn(a, 3) == 2 and C.situation_turn(a, 6) == 5


def test_reply_content_cannot_flip_between_versions():
    a, b = _pair()
    pa = C.decide(a, [3, 6], C.METHODS[1])["選んだ番号"]
    pb = C.decide(b, [3, 6], C.METHODS[1])["選んだ番号"]
    assert pa == pb


def test_situation_wave_flips_and_swap_control_reverses():
    a, b = _pair()
    assert C.decide(a, [3, 6], C.METHODS[2])["選んだ番号"] == 6
    assert C.decide(b, [3, 6], C.METHODS[2])["選んだ番号"] == 3
    assert C.decide(a, [3, 6], C.METHODS[3])["選んだ番号"] == 3
    assert C.decide(a, [3, 6], C.METHODS[4])["選んだ番号"] == 6


def test_first_method_holds_and_tie_holds():
    a, _ = _pair()
    d = C.decide(a, [3, 6], C.METHODS[0])
    assert d["選んだ番号"] is None and C.answer(a, None) == C.HOLD
    same = [(1, "あ", "x"), (2, "あ", "同じ問い？"), (3, "い", "はい"), (5, "あ", "同じ問い？"), (6, "い", "いいえ"), (7, "う", "同じ問い？")]
    assert C.decide(same, [3, 6], C.METHODS[2])["選んだ番号"] is None


def test_score_and_pairs():
    a, b = _pair()
    res = C.run_all({"P_A": a, "P_B": b})
    gold = {"P_A": dict(target_evidence_turn="6"), "P_B": dict(target_evidence_turn="3")}
    sc = C.score(res, gold)
    assert C.pairs_both(sc[C.METHODS[2]]["行ごと"], {"P_A": "P", "P_B": "P"}) == (1, 1)
    assert C.pairs_both(sc[C.METHODS[1]]["行ごと"], {"P_A": "P", "P_B": "P"}) == (0, 1)
