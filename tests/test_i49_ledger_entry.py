"""入口から表へ v0.1 の形のテスト（解析は通さず、語の並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402

# 「1日目の x は y にありました。」（日が物に nmod）
NMOD = [(1, "1", "NUM", 2, "compound", "1"), (2, "日", "NOUN", 3, "compound", "日"), (3, "目", "NOUN", 5, "nmod", "目"),
        (4, "の", "ADP", 3, "case", "の"), (5, "x", "NOUN", 9, "nsubj", "x"), (6, "は", "ADP", 5, "case", "は"),
        (7, "y", "NOUN", 9, "obl", "y"), (8, "に", "ADP", 7, "case", "に"), (9, "ある", "VERB", 0, "ROOT", "あり"),
        (10, "た", "AUX", 9, "aux", "た")]
# 「x を y へ 移す 予定 です。」
PLAN = [(1, "x", "NOUN", 5, "obj", "x"), (2, "を", "ADP", 1, "case", "を"), (3, "y", "NOUN", 5, "obl", "y"),
        (4, "へ", "ADP", 3, "case", "へ"), (5, "移す", "VERB", 6, "acl", "移す"), (6, "予定", "NOUN", 0, "ROOT", "予定"),
        (7, "です", "AUX", 6, "cop", "です")]


def test_day_on_thing_becomes_event_day_and_thing_drops_it():
    r = LE.read(NMOD)
    assert r["物"] == "x" and r["先"] == "y" and r["日"] == 1 and r["日の出所"] == "物への nmod" and r["実行"]


def test_plan_is_not_execution():
    r = LE.read(PLAN)
    assert r["主な述語"] == "移す" and r["物"] == "x" and r["先"] == "y" and not r["実行"]

# 「x を y へ 移し ませ ん でし た」
NEGS = [(1, "x", "NOUN", 5, "obj", "x"), (2, "を", "ADP", 1, "case", "を"), (3, "y", "NOUN", 5, "obl", "y"),
        (4, "へ", "ADP", 3, "case", "へ"), (5, "移す", "VERB", 0, "ROOT", "移し"), (6, "ます", "AUX", 5, "aux", "ませ"),
        (7, "ぬ", "AUX", 5, "aux", "ん"), (8, "です", "AUX", 5, "aux", "でし"), (9, "た", "AUX", 5, "aux", "た")]


def test_negation_on_main_predicate_is_not_execution():
    r = LE.read(NEGS)
    assert r["否定"] == ["ぬ"] and not r["実行"]
    assert LE.read(NEGS, neg=False)["実行"]
