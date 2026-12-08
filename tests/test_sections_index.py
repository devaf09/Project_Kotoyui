"""記録の節の一覧が古くなっていないか（tools/make_sections_index.py で作り直した物と同じか）を確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import make_sections_index as M  # noqa: E402


def test_index_is_up_to_date_and_covers_every_section():
    with open(M.SRC, encoding="utf-8") as f:
        text = f.read()
    with open(M.OUT, encoding="utf-8") as f:
        assert f.read() == M.build(text), "python tools/make_sections_index.py で作り直す"
    secs = M.sections(text)
    assert [s[0] for s in secs] == list(range(1, len(secs) + 1))            # 番号は 1 から順に、抜けなし
    assert all(("| %d | %s |" % (s[0], s[1].replace("|", "／"))) in M.build(text) for s in secs)
    assert M.tags("x（試験部品、未見の確認）", M.ENTRY) == "部品" and M.tags("x（試験部品、未見の確認）", M.FRESH) == "初見"


def test_row_takes_title_as_is_with_board_numbers_and_files():
    text = "# x\n\n## 1. 題 A: 結果（#12）\n\n本文 #345 と `tools/a_b.py`、#12、#7。\n\n## 2. 題 B（通常入口、開発比べ）\n\n`intervention/past/c.py` 試験側が渡す。\n"
    s = M.sections(text)
    assert M.row(s[0]) == "| 1 | 題 A: 結果（#12） | — | — | — | #12・#345 | `tools/a_b.py` | 3 |"
    assert M.row(s[1]) == "| 2 | 題 B（通常入口、開発比べ） | 通常入口 | 開発 | 「試験側が」 | — | `intervention/past/c.py` | 7 |"
    assert M.theme_of(1) == M.THEMES[0][1] and M.theme_of(245) == M.THEMES[-1][1] and M.theme_of(144) == M.THEMES[8][1]
