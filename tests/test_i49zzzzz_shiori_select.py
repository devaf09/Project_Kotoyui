"""栞・選択の契約 v0.1（掲示板 #457）の確かめ。本文は手で作った架空の物。"""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_chapter as S  # noqa: E402
import i49zzzzz_shiori_select as P  # noqa: E402

TEXT = "第一章\n甲は箱を拾った。乙が棚を拭いた。\n\n第二章\n丙が来た。箱は棚にある。\n\n第三章\n戸が鳴った。丁が箱を持って行った。\n"
QS = [dict(id="Q1", after_chapter=1, text="箱を持って行ったのは誰？"), dict(id="Q2", after_chapter=3, text="箱を持って行ったのは誰？")]
QT = {q["id"]: q["text"] for q in QS}
KEYS = {"Q1": dict(kind="人物", acceptable_sets=None, answer=None), "Q2": dict(kind="人物", acceptable_sets=[["3.1.2"]], answer="丁")}


def rows(given=None):
    return S.run_window(TEXT, "W", QS, 1, given=given)


def test_input_has_only_question_and_sentences_in_text_order():
    r = [x for x in rows({"Q1": [], "Q2": ["W.3.1.2"]}) if x["問いID"] == "Q2"][0]
    for m in S.METHODS:
        for c in r["窓"][m]:
            inp = P.make_input(r, QT["Q2"], m, c)
            assert set(inp) == {"問い", "文"}
            assert all(set(s) == {"出典ID", "本文"} for s in inp["文"])
            ids = [s["出典ID"] for s in inp["文"]]
            assert ids == sorted(ids, key=P._order)
            assert set(ids) == set(r["窓"][m][c]["窓"])
            assert m not in json.dumps(inp, ensure_ascii=False) and c not in json.dumps(inp, ensure_ascii=False)
    d = P.make_input(r, QT["Q2"], S.METHODS[0], S.MODES[3])
    assert d["文"] == [dict(出典ID="W.3.1.2", 本文="丁が箱を持って行った。")]


def test_default_is_not_connected_and_not_counted_as_answer():
    recs = P.run_select(rows(), QT)
    assert recs and all(r["出力"] == {"状態": "未接続"} and r["出所"] == "実出力" for r in recs)
    sc = P.score_select(recs, KEYS)
    for c, t in sc["集計"]["実出力"].items():
        assert t["未接続"] == sum(t.values())
    assert sc["集計"]["模擬"] == {}


def _rec(out, ids, q="Q2"):
    return dict(作品ID="W", 問いID=q, 方式="m", 条件="c", 出所="模擬", 出力=out,
                入力=dict(問い=QT[q], 文=[dict(出典ID=f"W.{i}", 本文="") for i in ids]))


def test_fixed_outputs_are_told_apart():
    win = ["3.1.1", "3.1.2"]
    k = KEYS["Q2"]
    c = lambda o, ids=win, acc=(): P.classify(_rec(o, ids), k, acc)["分類"]
    assert c(dict(状態="選択", 指す表現="丁", 根拠ID=["W.3.1.2"])) == "根拠つき正答"
    assert c(dict(状態="選択", 指す表現="甲", 根拠ID=["W.3.1.2"])) == "別人"
    assert c(dict(状態="選択", 指す表現="丁", 根拠ID=[])) == "根拠なしの正答"
    assert c(dict(状態="選択", 指す表現="丁", 根拠ID=["W.3.1.1"])) == "根拠なしの正答"
    assert c(dict(状態="選択", 指す表現="運んだ人", 根拠ID=["W.3.1.2"]), acc=["運んだ人"]) == "根拠つき正答"
    assert c(dict(状態="選択", 指す表現="運んだ人", 根拠ID=["W.3.1.2"])) == "別人"
    assert c(dict(状態="保留", 根拠ID=["W.3.1.1"])) == "保留（根拠は窓に在った）"
    assert c(dict(状態="保留", 根拠ID=[]), ids=["3.1.1", "1.1.1"]) == "保留（この窓では妥当・全文基準では未回答）"
    assert c(dict(状態="未接続")) == "未接続"
    q1 = lambda o: P.classify(_rec(o, ["1.1.1"], "Q1"), KEYS["Q1"])["分類"]
    assert q1(dict(状態="保留", 根拠ID=[])) == "保留（既読全文でも決まらない）"
    assert q1(dict(状態="選択", 指す表現="甲", 根拠ID=["W.1.1.1"])) == "根拠の無い問いで選択"


def test_mock_is_marked_and_bad_output_stops():
    key = f"Q2|{S.METHODS[1]}|{S.MODES[0]}"
    recs = P.run_select(rows(), QT, mock={key: dict(状態="選択", 指す表現="丁", 根拠ID=["W.3.1.2"])})
    mk = [r for r in recs if r["出所"] == "模擬"]
    assert len(mk) == 1 and mk[0]["問いID"] == "Q2"
    sc = P.score_select(recs, KEYS)
    assert sum(sc["集計"]["模擬"][S.MODES[0]].values()) == 1
    with pytest.raises(AssertionError):
        P.run_select(rows(), QT, mock={key: dict(状態="答え")})
    with pytest.raises(AssertionError):
        P.run_select(rows(), QT, mock={key: dict(状態="選択", 根拠ID=[])})


def test_cli_select_and_score(tmp_path):
    t, q, k = tmp_path / "t.txt", tmp_path / "q.json", tmp_path / "k.json"
    t.write_text(TEXT, encoding="utf-8")
    q.write_text(json.dumps(dict(work_id="W", questions=QS), ensure_ascii=False), encoding="utf-8")
    k.write_text(json.dumps(dict(work_id="W", **KEYS), ensure_ascii=False), encoding="utf-8")
    tool = os.path.join(ROOT, "tools", "i49zzzzz_shiori_chapter_run.py")
    run = lambda *a: subprocess.run([sys.executable, tool, *a], capture_output=True, text=True, encoding="utf-8")
    r = run("window", "--text", str(t), "--questions", str(q), "--out", str(tmp_path / "w.jsonl"), "--k", "1")
    assert r.returncode == 0, r.stderr
    r = run("select", "--results", str(tmp_path / "w.jsonl"), "--questions", str(q), "--out", str(tmp_path / "s.jsonl"))
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["内訳"] == {"実出力・未接続": 12}
    r = run("selectscore", "--results", str(tmp_path / "s.jsonl"), "--keys", str(k), "--out", str(tmp_path / "c.json"))
    assert r.returncode == 0, r.stderr
    assert json.loads((tmp_path / "c.json").read_text(encoding="utf-8"))["集計"]["実出力"][S.MODES[0]]["未接続"] == 4


def test_evidence_outside_window_is_counted_apart():
    r = P.classify(_rec(dict(状態="選択", 指す表現="丁", 根拠ID=["W.3.1.2", "W.1.1.1"]), ["3.1.2"]), KEYS["Q2"])
    assert r["窓の外の根拠ID"] == 1 and r["分類"] == "根拠つき正答"
    assert P.classify(_rec(dict(状態="未接続"), ["3.1.2"]), KEYS["Q2"])["窓の外の根拠ID"] == 0
