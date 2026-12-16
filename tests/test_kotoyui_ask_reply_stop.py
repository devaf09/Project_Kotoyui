"""別の時の語で止める対照の道具の形のテスト（空の解析と、手で組んだ語だけ。本物の解析器は使わない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_reply_stop_run as T  # noqa: E402
from test_kotoyui_ask_reply_time import empty, fake  # noqa: E402


def tok(no, word, pos, head, dep):
    return (no, word, pos, head, dep, word)


# x(時) ← j(cop) ← n(fixed)、x は y(時・根) に掛かる、y ← d(cop)
HAND = [tok(1, "x", "NOUN", 4, "advcl"), tok(2, "j", "AUX", 1, "cop"), tok(3, "n", "AUX", 2, "fixed"), tok(4, "y", "NOUN", 0, "ROOT"), tok(5, "d", "AUX", 4, "cop")]


def test_material_fixed():
    assert len(T.FIX) == 4 and len(T.OPEN) == 4 and sum(len(e) for _, e in T.OPEN.values()) == 7
    assert sorted(c for _, c, _ in T.FIX.values()) == ["夜", "夜", "昼", "昼"] and len(T.SAME) == 2 and len(T.OPPOSITE) == 4


def test_stop_drops_the_other_time_word_and_keeps_own_side():
    y = T.collect(HAND, "y", ["x"])
    assert y["切らない"] == ["x", "j", "d"] and y["切る"] == ["d"]
    x = T.collect(HAND, "x", ["y"])                 # 自分が相手の下に在っても、自分の下は残す
    assert x["切らない"] == ["j", "n"] and x["切る"] == ["j", "n"]
    assert T.collect(HAND, "無い語", [])["見つかった"] is False


def test_sig_compares_per_time_word():
    v = dict(時の語={"x": dict(切る=["j"]), "y": dict(切る=["d"])})
    assert T.sig(v, "切る") != T.sig(v, "切る", "y") and "j" not in T.sig(v, "切る", "y")


def test_run_with_fake_parse_keeps_shape():
    res = T.run(fake({}), empty)
    assert set(res["訂正"]) == set(T.FIX) and set(res["後半"]) == set(T.OPEN) and res["数え"]["止まった"] == [] and T.lines_of(res)
    assert set(res["数え"]["対"]) >= {"内容語", "語の全部"} and res["数え"]["切る"]["数"]["関係の言葉の取り落とし"] == 7
