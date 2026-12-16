"""遡りと元の行の重ねの診断の道具の形のテスト（解析は使わない。語の切り方は手で置いた見せかけ）。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trace_back_run as B  # noqa: E402

# 見せかけの解析: 「／」で区切った語を内容語として返す（材料の文は読まない）
WORDS = {"あかさ？": ["あか", "さ"], "あかたな。": ["あか", "たな"], "たなはま。": ["たな", "はま"], "やらわ。": ["やらわ"], "はまや。": ["はま", "や"]}


def parse(text, sents=False):
    return [(i, w, "NOUN", 0, "", w) for i, w in enumerate(WORDS.get(text, []))]


def test_fixed():
    assert len(B.COLS) == 6 and B.MAIN_COLS == B.COLS[1:5] and B.MAX_STAGE == 3 and len(B.KEYS) == 5
    assert all(len(B.rows_of(n)) == 5 and B.rows_of(n)[0] == B.HABIT and B.rows_of(n)[3] == B.KEYS[n][0] for n in B.KEYS)
    assert all(set(need) <= {1, 4} and 4 in need for _, need in B.KEYS.values())


def test_cue_is_from_row_only_and_surface_form():
    assert B.cue_of(parse, "あかたな。", "あかさ？") == ["たな"]
    assert B.cue_of(parse, "はまや。", "あかさ？") == ["はま", "や"]
    assert B.word_grams(["はま", "や"]) == ["はま"] and B.cue_wave(["や"]) is None
    w = B.cue_wave(["たな"])
    assert w.shape == (B.DIMS,) and np.allclose(np.abs(w), 1.0)


def test_stage_picks_unvisited_and_marks(monkeypatch):
    rows = ["あかたな。", "たなはま。", "やらわ。"]
    q = B.RC.wave("あかさ？")
    s = B.stage(rows, [("問い", q)], set(), B.RC.grams("あかさ？"), {"あか"})
    assert s["選んだ行"] == 1 and s["順位"][1] == 1 and s["共有した二つ組"] == ["あか"] and s["共有の区分"] == B.KINDS[0]
    s2 = B.stage(rows, [("問い", q)], {1}, B.RC.grams("あかさ？"), {"あか"})
    assert s2["既に選んだ行が首位"] == [1] and s2["選んだ行"] in (2, 3) and s2["共有の区分"] == B.KINDS[2]
    s3 = B.stage(rows, [("手掛かり", B.cue_wave(["たな"]))], {1}, {"たな"}, {"たな"})
    assert s3["選んだ行"] == 2 and s3["選んだ行でいちばん近い成分"] == "手掛かり" and s3["共有の区分"] == B.KINDS[0]
    # 句点だけの共有は「それ以外だけ」に入る
    s4 = B.stage(["やら。"], [("行", B.RC.wave("まみむ。"))], set(), B.RC.grams("まみむ。") | {"ら。"}, {"まみ", "みむ"})
    assert s4["共有した二つ組"] == ["ら。"] and s4["内容の語の中の共有"] == [] and s4["共有の区分"] == B.KINDS[1]
    assert B.stage(rows, [("問い", q)], {1, 2, 3}, set(), set())["止まった"] == "残りの行が無い"
    assert B.stage(["あか。", "あか。"], [("問い", q)], set(), set(), set())["止まった"] == "首位が同点"


def test_material_properties():
    g = B.RC.grams
    assert g(B.KEYS["2b 類推・字の重ならない言い換え"][0]) & g(B.HABIT) == set()
    assert g(B.KEYS["4 根拠不足"][0]) & g(B.HABIT) == set()
    assert all(g(x) & g(B.QUESTION) == set() for x in (B.HABIT,) + B.OTHERS) and all(g(x) & g(B.HABIT) == set() for x in B.OTHERS)
    assert all(g(k) & g(B.QUESTION) for k, _ in B.KEYS.values())


def test_trace_columns(monkeypatch):
    monkeypatch.setattr(B, "QUESTION", "あかさ？")
    monkeypatch.setattr(B, "rows_of", lambda name: ["はまや。", "やらわ。", "たなはま。", "あかたな。", "やらわ。"])
    monkeypatch.setattr(B, "KEYS", {"例": ("あかたな。", (4, 3))})
    now = B.trace(parse, "例", B.COLS[0])
    assert now["選んだ行の並び"] == [4] and now["止まった理由"] == "現行は段 1 だけ" and now["到達段"] == {4: 1, 3: None}
    for c in B.COLS[1:]:
        t = B.trace(parse, "例", c)
        assert t["段ごと"][0]["選んだ行"] == 4 and t["段ごと"][1]["出発行"] == 4 and t["段ごと"][1]["手掛かり"] == ["たな"]
        assert t["段ごと"][1]["選んだ行"] == 3 and t["到達段"] == {4: 1, 3: 2} and len(t["段ごと"]) <= 3
        assert t["内容の語の共有で着いた段"] == {4: 1, 3: 2} and t["止めていたら"]["並び"][:2] == [4, 3]
        assert all(i not in (4, 3) for i in t["止めていたら"]["余計な行"])
    out = B.run(parse)
    assert out["数え"]["比べられる段"]["例"][0] == 2 and out["数え"]["段 2 の手掛かり"]["例"] == ["たな"]
    assert out["数え"][B.COLS[0]]["要る行に全部着いた例"] == [] and out["数え"][B.COLS[4]]["要る行に全部着いた例"] == ["例"]


def test_lure_rows_are_appended_and_watched(monkeypatch):
    g = B.RC.grams
    assert B.LURE_ROWS == (6, 7) and len(B.LURES) == 2
    assert g(B.LURES[0]) & g(B.QUESTION) == set() and g(B.LURES[1]) & g(B.QUESTION) == {"丸い"}
    assert g(B.LURES[0]) & g(B.HABIT) and all(g(x) & g(k) for x in B.LURES[:1] for k in (B.KEYS["2 類推"][0],))
    assert "いる" not in B.LURES[0] and g(B.LURES[0]) & g(B.KEYS["2b 類推・字の重ならない言い換え"][0]) == set()
    monkeypatch.setattr(B, "LURE_ON", True)
    r = B.rows_of("1 直接")
    assert len(r) == 7 and r[:5] == [B.HABIT, B.OTHERS[0], B.OTHERS[1], B.KEYS["1 直接"][0], B.OTHERS[2]] and tuple(r[5:]) == B.LURES
    monkeypatch.setattr(B, "LURE_ON", False)
    assert len(B.rows_of("1 直接")) == 5
    steps = [dict(段=1, 出発行=None, 点={1: .1, 4: .9, 6: .2, 7: .3}, 選んだ行=4), dict(段=2, 出発行=4, 点={1: .5, 4: .9, 6: .6, 7: .1}, 選んだ行=6),
             dict(段=3, 出発行=6, 点={1: .5, 4: .9, 6: .9, 7: .1}, 選んだ行=1)]
    w = B.watch(steps)
    assert w[0]["行"][1]["順位"] == 2 and w[0]["行"][6]["順位"] == 1 and w[0]["行"][7]["順位"] == 3 and 6 not in w[1]["行"] and w[1]["行"][1]["順位"] == 1
