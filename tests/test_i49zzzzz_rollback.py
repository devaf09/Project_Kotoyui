"""I49zzzzz 段 9 の続き（掲示板 #181 の P0-A、固定点 #183: 反証で誤った訂正を戻す）の確かめ。"""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_rollback as B  # noqa: E402


def test_once_counted_numbers():
    r = B.measure()
    me = {w: r[w]["比べ"][B.COMPARE[2]] for w in B.WORLDS}
    assert [(me[w]["集計"]["救った"], me[w]["集計"]["壊した"], me[w]["集計"]["保留"], me[w]["介入"]) for w in B.WORLDS] == [(2, 0, 0, 2), (2, 0, 0, 2), (0, 0, 2, 0), (2, 0, 0, 2), (0, 0, 0, 0)]
    assert all(r[w]["比べ"][B.COMPARE[0]]["集計"]["誤りのまま"] == 2 for w in B.WORLDS)
    assert r["競合"]["比べ"][B.COMPARE[1]]["集計"]["救った"] == 2
    assert all(r[w]["選ぶ段"]["別の記録"] == 0 and r[w]["選ぶ段"]["付けない_逃した"] == 0 for w in B.WORLDS)


def test_inputs_and_unrelated_records_unchanged():
    r = B.measure()
    for w in B.WORLDS:
        for m in B.COMPARE:
            c = r[w]["比べ"][m]
            assert c["元の記録が不変"] and c["触っていない記録が不変"]
            assert c["最大の点差の大きさ"][1] <= c["最大の点差の大きさ"][0]          # 重複で確信（点差）が増えない
            assert all(p["区分"] == "正しいまま" and p["印"] is None for cid, p in c["記録ごと"].items() if cid.endswith("_P"))


def test_duplicate_counts_once_and_rerun_is_same():
    a, b = B.run("重複"), B.run("重複")
    assert a == b
    logs = a["比べ"][B.COMPARE[2]]["介入の記録"]
    assert len(logs) == 2 and all(len(e["出典"]) == 1 and e["印"] == B.MARK_UNDONE for e in logs)


def test_revert_does_not_mutate_argument():
    r = B.run("基本")
    rows = r["後報の行"]
    conv, later, gold, texts, follow = B.U.day1()
    mem = B.X.diaries()
    rec0 = B.F.first_read(conv, mem, B.F.DAY1_TASKS)
    rec1, _, _ = B.F.reflect(rec0, conv, later, mem, B.F.DAY1_TASKS)
    snap = copy.deepcopy(rec1)
    new, log, _ = B.revert(rec1, rows, B.COMPARE[2])
    assert rec1 == snap and all(new[e["記録"]]["解釈"] == rec0[e["記録"]]["解釈"] for e in log)


def test_known_gap_reflecting_again_reapplies_the_correction():
    # 測った事実の記録（直していない）: 戻した後に同じ後の発話で振り返りをやり直すと、戻した訂正がまた入る
    r = B.run("基本")["比べ"][B.COMPARE[2]]
    assert r["介入"] == 2 and r["再度の振り返りで訂正が戻った数"] == 2


def test_guard_once_counted_numbers():
    r = B.measure_guard()
    again = {k: [r["入力"][k][g]["訂正がまた入った"] for g in B.GUARDS] for k in B.INPUTS}
    assert [again[k] for k in B.INPUTS[:3]] == [[2, 0, 0], [2, 0, 0], [2, 2, 0]]      # 再発（分母 2）
    assert again[B.INPUTS[3]] == [2, 2, 2]                                              # 独立した観察は止めない
    assert all(r["入力"][B.INPUTS[4]][g]["解釈が変わった"] == 0 for g in B.GUARDS)
    assert all(r["入力"][B.INPUTS[4]][g]["根拠に足した"] == 2 for g in B.GUARDS[1:])
    assert r["足した手置き規則"] == {B.GUARDS[0]: 0, B.GUARDS[1]: 2, B.GUARDS[2]: 3}


def test_guard_leaves_other_records_and_inputs_alone():
    r = B.measure_guard()
    assert r["出発点と元の発話が不変"]
    for k in B.INPUTS:
        for g in B.GUARDS:
            x = r["入力"][k][g]
            assert x["別の用件が変わった"] == 0 and x["別の用件が A と違う"] == 0 and x["印と反証の出典が残った"] == 2
            if g != B.GUARDS[0]:
                assert x["戻した根拠をまた読んだ"] == 0
    assert all(len(v) == (1 if c.endswith("_Q") else 0) for c, v in r["保持した履歴"].items())
