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


def test_confirm_table_columns():
    rows = F.confirm_table()
    assert len(rows) == 3 * len(F.FOLLOW)
    for r in rows:
        if r["後報"] in ("引用（再掲）", "両方に合う", "後報なし"):
            assert r["参照"][0] == r["自力"][0] == "未確認"
        if r["後報"] == "似た別件の確認":
            assert r["参照"][0] == "未確認" and r["自力"][0] == "支持"


def test_observation_after_now_is_not_used():
    conv, later, gold, mem, rec0 = _setup()
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    obs = F.follow_up("訂正_甲", rec0["訂正_甲"], rec1["訂正_甲"], F.FOLLOW[0])
    by = {c["ID"]: c for c in conv}
    lid = {u["番号"]: u for u in later}
    assert F.judge(rec1["訂正_甲"], by["訂正_甲"]["発話"], lid, obs, mem, F.DAY1_TASKS, "参照", now=F.T_OBSERVE - 1)[0] == "未確認"


def test_waiting_learns_nothing_without_reports():
    r = F.measure_confirm()
    a = r["後報なし / 後報待ち・参照"]
    assert a["翌日"] == r["後報なし / 経験の持ち越しなし"]["翌日"]
    t = r["後報が本当の事を言う / 後報待ち・参照"]
    assert t["経験"]["1"]["役立った"] == 2 and t["経験"]["1"]["崩した"] == 1
