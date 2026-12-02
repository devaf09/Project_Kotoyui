"""I49zzzzz 段 9 の続き（掲示板 #174、各段の実出力をつないだ一本の模擬履歴）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_pipeline as P  # noqa: E402


def _short(d):
    return {m: {k: sum(g[k] for g in gs.values()) for k in ("当たり", "取り違え", "救った", "壊した", "手数")} for m, gs in d.items()}


def test_true_world_reproduces_reference():
    r = P.measure()
    h = r["一本の履歴"][P.TRUE_CASE]
    assert [(e["記録"], e["結果"]) for e in h["経験"]] == [(e["記録"], e["結果"]) for e in r["参照"]["経験"]]
    assert _short(h["翌日"]) == _short(r["参照"]["翌日"])
    assert h["正しい記録へ付いた"] == 3 and h["質問回数"] == 1


def test_answer_alone_does_not_confirm():
    h = P.history("c3 答え=夕方・中身=両方に合う")
    row = [t for t in h["後報の行"] if t["正しい記録"] == "誤修正の罠"][0]
    assert row["付けた"] == "誤修正の罠" and row["結果"] == "未確認"
    for c in ("c1 答えなし・中身=変更前", "c2 引用・中身=変更前"):
        row = [t for t in P.history(c)["後報の行"] if t["正しい記録"] == "誤修正の罠"][0]
        assert row["付けた"] is None and row["結果"] == "未確認"


def test_pairs():
    a2 = P.history("a2 答え=夕方・中身=変更後")["経験"][-1]
    assert (a2["記録"], a2["結果"]) == ("誤修正の罠", "支持")
    b2 = P.history("b2 答え=昼・中身=変更前")["経験"][-1]
    assert (b2["記録"], b2["結果"]) == ("訂正_乙", "反証")


def test_answer_not_read_before_arrival():
    h = P.history(P.TRUE_CASE, now=P.T_ASK)
    row = [t for t in h["後報の行"] if t["正しい記録"] == "誤修正の罠"][0]
    assert row["質問した"] and row["付けた"] is None
