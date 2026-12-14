"""役の経験 v0.1 の形のテスト（解析は通さず、語の並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49_role_exp as RX  # noqa: E402

Q_WHEN = [(1, "いつ", "PRON", 2, "advmod", "いつ"), (2, "移す", "VERB", 0, "ROOT", "移し")]
Q_WHERE = [(1, "どこ", "PRON", 3, "obl", "どこ"), (2, "に", "ADP", 1, "case", "に"), (3, "置く", "VERB", 0, "ROOT", "置き")]
A_DAY = [(1, "三", "NUM", 3, "compound", "三"), (2, "日", "NOUN", 3, "compound", "日"), (3, "後", "NOUN", 5, "obl", "後"),
         (4, "に", "ADP", 3, "case", "に"), (5, "移す", "VERB", 0, "ROOT", "移し")]
A_TWO = [(1, "三", "NUM", 3, "compound", "三"), (2, "日", "NOUN", 3, "compound", "日"), (3, "後", "NOUN", 8, "obl", "後"),
         (4, "3", "NUM", 6, "compound", "3"), (5, "番", "NOUN", 6, "compound", "番"), (6, "場所x", "NOUN", 8, "obl", "場所x"),
         (7, "へ", "ADP", 6, "case", "へ"), (8, "移す", "VERB", 0, "ROOT", "移し")]
FIVE = dict(句="五日後", 頭="後", 形の合図=["数"], 候補=["時", "場所"])


def test_when_confirms_form_unit_and_replay_counts_once():
    rx = RX.RoleExp()
    assert rx.confirm("q", Q_WHEN, "a", A_DAY)["結果"] == "確認"
    assert rx.confirm("q", Q_WHEN, "a", A_DAY)["結果"] == "同じ組（数えない）"
    r = rx.read(FIVE)
    assert r["形"] == dict(時=[1], 場所=[]) and r["全文"] == dict(時=[], 場所=[]) and not r["未学習"]


def test_two_candidates_are_undecided_and_kind_needs_one_word():
    rx = RX.RoleExp()
    assert rx.confirm("q", Q_WHEN, "a2", A_TWO)["結果"] == "未確定"
    assert rx.confirm("q2", Q_WHEN + Q_WHERE, "a", A_DAY)["結果"] == "問いの種類なし"
    assert rx.read(FIVE)["未学習"]


def test_head_only_unit_spreads_across_number_flag():
    rx = RX.RoleExp()
    rx.confirm("q", Q_WHEN, "a", A_DAY)
    bare = dict(句="後", 頭="後", 形の合図=[], 候補=["時"])
    r = rx.read(bare)
    assert r["形"] == dict(時=[], 場所=[]) and r["頭だけ"] == dict(時=[1], 場所=[]) and r["未学習"]
