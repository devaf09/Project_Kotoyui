"""先の語の置き換えの読み出しの形のテスト（解析は通さない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ledger_entry_swap_run as S  # noqa: E402

PLAN = [(1, "x", "NOUN", 3, "obj", "x"), (2, "を", "ADP", 1, "case", "を"), (3, "移す", "VERB", 0, "ROOT", "移す")]


def test_two_groups_keep_only_numeric_lines_and_copies():
    seen = []
    res = S.run({"元": "p", "先": "q"}, lambda s: seen.append(s) or PLAN)
    assert list(res["群"]) == ["元の語", "置換", "元も置換"]
    assert set(res["群"]["置換"]["文"]) == set(S.KEEP_LINES) and set(res["群"]["置換"]["写し"]) == set(S.KEEP_COPIES)
    assert any(S.SWAP_DST in s for s in seen) and any(S.SWAP_SRC in s for s in seen)
