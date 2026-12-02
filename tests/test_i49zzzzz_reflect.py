"""I49zzzzz 段 9 の下調べ（休止中の振り返り、掲示板 #159）の確かめ。"""
import inspect
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_reflect as F  # noqa: E402
import i49zzzzz_reread as X  # noqa: E402


def _setup():
    conv, later, gold = F.day1()
    mem = X.diaries()
    return conv, later, gold, mem, F.first_read(conv, mem, F.DAY1_TASKS)


def test_reflect_takes_no_gold_and_keeps_original():
    assert "gold" not in inspect.signature(F.reflect).parameters
    conv, later, _, mem, rec0 = _setup()
    before = repr(rec0)
    F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    assert repr(rec0) == before


def test_re_presented_utterance_is_not_new_evidence():
    conv, later, _, mem, rec0 = _setup()
    new, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    r = new["同じ一言の再提示"]
    assert r["解釈"] == rec0["同じ一言の再提示"]["解釈"] and "同じ一言の再提示.後" not in r["読んだ番号"]


def test_update_is_undoable():
    conv, later, _, mem, rec0 = _setup()
    new, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    r = new["訂正_甲"]
    assert r["解釈"] != rec0["訂正_甲"]["解釈"]
    u = F.undo(r)
    assert (u["解釈"], u["点差"], u["読んだ番号"]) == (rec0["訂正_甲"]["解釈"], rec0["訂正_甲"]["点差"], rec0["訂正_甲"]["読んだ番号"])


def test_counts():
    r = F.measure()
    a, b, c = (r[m] for m in F.METHODS)
    assert a["過去"]["誤りのまま"] == 2 and a["過去"]["正しい修正"] == 0
    assert b["過去"]["正しい修正"] == 2 and b["過去"]["誤修正"] == 1 and b["過去"]["未確定を保てた"] == 1
    assert b["翌日"] == a["翌日"]
    assert c["翌日に読み直す組"] == ["0", "1"]
    assert (c["翌日"]["取り違え"], c["翌日"]["有益な再読"], c["翌日"]["不要な再読"], c["翌日"]["有害な再読"]) == (1, 4, 2, 1)
