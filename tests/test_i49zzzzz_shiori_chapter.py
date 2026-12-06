"""栞・章読み段 v0.1（掲示板 #437）の確かめ。本文は手で作った架空の物。"""
import copy
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_chapter as S  # noqa: E402

TEXT = "説明の行。\n二行目の説明。\n\n第一章\n甲は箱を拾った。「明日返す」と乙が言った。\n\n第二章\n丙が来た。箱は棚にある。\n\n第三章\n丁が箱を持って行った。\n"
QS = [dict(id="Q1", after_chapter=1, text="箱を拾ったのは誰？"), dict(id="Q2", after_chapter=1, text="箱を持って行くのは誰？"),
      dict(id="Q3", after_chapter=3, text="箱を最後に持って行ったのは誰？")]


def test_parse_skips_head_and_counts_paragraphs_and_sentences():
    ch = S.parse_work(TEXT, "W")
    assert [c["章"] for c in ch] == [1, 2, 3]
    assert [len(c["段落"]) for c in ch] == [1, 1, 1]
    assert ch[0]["段落"][0]["文"] == ["甲は箱を拾った。", "「明日返す」と乙が言った。"]
    assert S._num("十二") == 12 and S._num("３") == 3


def test_reads_in_order_without_lookahead_and_questions_do_not_change_memory():
    rows, st = S.run(TEXT, "W", QS)
    assert [r["問いID"] for r in rows] == ["Q1", "Q2", "Q3"]
    assert rows[0]["読了位置"] == "第1章末" and rows[0]["索引の文の数"] == 2 and rows[0]["既読範囲"] == ["W.1.1.1", "W.1.1.2"]
    for r in rows[:2]:
        for hits in r["根拠"].values():
            assert all(h["位置"].startswith("W.1.") for h in hits)
    assert rows[2]["索引の文の数"] == 5 and rows[2]["選択"] == S.SKIP and rows[2]["生成文"] == S.SKIP
    assert [h["順位"] for h in rows[2]["根拠"]["文字の二つ組"]] == [1, 2, 3]
    st2 = copy.deepcopy(st)
    S.ask(st2, QS[0])
    assert st2 == st


def test_stop_save_resume_equals_straight_run():
    whole, _ = S.run(TEXT, "W", QS)
    first, st = S.run(TEXT, "W", QS, stop_after=1)
    assert st["読了章"] == 1 and len(st["索引"]) == 2 and [r["問いID"] for r in first] == ["Q1", "Q2"]
    saved = json.loads(json.dumps(st, ensure_ascii=False))
    rest, st3 = S.run(TEXT, "W", QS, state=saved)
    assert first + rest == whole and st3["読了章"] == 3


def test_resume_refuses_other_text_or_version_and_label_fields():
    _, st = S.run(TEXT, "W", QS, stop_after=1)
    with pytest.raises(AssertionError):
        S.run(TEXT.replace("丁", "戊"), "W", QS, state=copy.deepcopy(st))
    bad = dict(st, 版="古い版")
    with pytest.raises(AssertionError):
        S.run(TEXT, "W", QS, state=bad)
    with pytest.raises(AssertionError):
        S.run(TEXT, "W", [dict(QS[0], answer="甲")])


def test_cli_resume_in_new_process(tmp_path):
    t = tmp_path / "w.txt"
    t.write_text(TEXT, encoding="utf-8")
    q = tmp_path / "q.json"
    q.write_text(json.dumps(dict(work_id="W", questions=QS), ensure_ascii=False), encoding="utf-8")
    tool = os.path.join(ROOT, "tools", "i49zzzzz_shiori_chapter_run.py")
    run = lambda *a: subprocess.run([sys.executable, tool, *a], capture_output=True, text=True, encoding="utf-8")
    assert run("run", "--text", str(t), "--questions", str(q), "--out", str(tmp_path / "all.jsonl")).returncode == 0
    assert run("run", "--text", str(t), "--questions", str(q), "--out", str(tmp_path / "a.jsonl"), "--stop-after", "1", "--state", str(tmp_path / "s.json")).returncode == 0
    st = json.loads((tmp_path / "s.json").read_text(encoding="utf-8"))
    assert st["読了章"] == 1 and all(e["位置"].startswith("W.1.") for e in st["索引"])
    assert run("resume", "--text", str(t), "--questions", str(q), "--state", str(tmp_path / "s.json"), "--out", str(tmp_path / "b.jsonl")).returncode == 0
    same = run("same", "--a", str(tmp_path / "all.jsonl"), "--b", str(tmp_path / "a.jsonl"), str(tmp_path / "b.jsonl"))
    assert same.returncode == 0, same.stdout + same.stderr


def test_window_modes_same_extra_count_and_no_lookahead():
    _, st = S.run(TEXT, "W", QS, stop_after=3)
    w = S.window(st, "箱を最後に持って行ったのは誰？", "文字の二つ組", 1)
    a, b, c = (w[m] for m in S.MODES[:3])
    assert len(a["窓"]) == 3 and b["窓"][:3] == a["窓"] and len(b["窓"]) == 4 and c["窓"][:3] == a["窓"]
    assert b["追加した文の数"] == c["追加した文の数"] == 1
    assert c["窓"][3] not in a["窓"]
    assert S.MODES[3] not in w
    order = [e["位置"] for e in st["索引"]]
    assert S.neighbors(st, order[2], 2, set()) == [order[1], order[3]]
    assert S.neighbors(st, order[0], 2, set()) == [order[1], order[2]]


def test_run_window_and_score_with_given():
    need = {"Q1": ["W.1.1.1"], "Q2": [], "Q3": ["W.3.1.1", "W.2.1.2"]}
    rows = S.run_window(TEXT, "W", QS, 1, given=need)
    assert [r["問いID"] for r in rows] == ["Q1", "Q2", "Q3"]
    d = rows[2]["窓"]["文字の二つ組"][S.MODES[3]]
    assert d["窓"] == need["Q3"] and d["未読で渡せなかった数"] == 0
    early = S.run_window(TEXT, "W", [dict(QS[0])], 1, given={"Q1": ["W.3.1.1"]})
    assert early[0]["窓"]["問いの波"][S.MODES[3]]["未読で渡せなかった数"] == 1
    sc = S.score_window(rows, need)
    t = sc["方式"]["文字の二つ組"][S.MODES[3]]
    assert t["必要な文"] == 3 and t["回収"] == 3 and t["全部回収した問い"] == 2 and t["必要なしの問い"] == 1
    assert sc["回答"] == "未測定"
    assert all(set(r["出典"]) >= set(r["窓"]["問いの波"][S.MODES[0]]["窓"]) for r in rows)


def test_cli_window_and_score(tmp_path):
    t = tmp_path / "w.txt"
    t.write_text(TEXT, encoding="utf-8")
    q = tmp_path / "q.json"
    q.write_text(json.dumps(dict(work_id="W", questions=QS), ensure_ascii=False), encoding="utf-8")
    need = tmp_path / "need.json"
    need.write_text(json.dumps({"Q1": ["W.1.1.1"], "Q2": [], "Q3": ["W.3.1.1"]}), encoding="utf-8")
    tool = os.path.join(ROOT, "tools", "i49zzzzz_shiori_chapter_run.py")
    run = lambda *a: subprocess.run([sys.executable, tool, *a], capture_output=True, text=True, encoding="utf-8")
    r = run("window", "--text", str(t), "--questions", str(q), "--out", str(tmp_path / "w.jsonl"), "--k", "1")
    assert r.returncode == 0, r.stderr
    r = run("windowscore", "--results", str(tmp_path / "w.jsonl"), "--keys", str(need), "--out", str(tmp_path / "s.json"))
    assert r.returncode == 0, r.stderr
    sc = json.loads((tmp_path / "s.json").read_text(encoding="utf-8"))
    assert set(sc["方式"]["問いの波"]) == set(S.MODES[:3])


def test_score_window_per_question_and_short_remaining():
    need = {"Q1": ["W.1.1.1"], "Q2": [], "Q3": ["W.3.1.1"]}
    rows = S.run_window(TEXT, "W", QS, 2, given=need)
    q1 = rows[0]["窓"]["問いの波"]
    assert q1[S.MODES[1]]["追加した文の数"] == q1[S.MODES[2]]["追加した文の数"] == 0
    sc = S.score_window(rows, need)
    q2 = [p for p in sc["問い別"] if p["問いID"] == "Q2"]
    assert q2 and all(p["既読に根拠なし"] and not p["全部そろった"] for p in q2)
    assert sc["保留判断"] == "未測定"
    assert len(sc["問い別"]) == 3 * 2 * 4


def test_score_record_does_not_change_windows_and_c_has_no_new_score():
    need = {"Q1": [], "Q2": []}
    rows = S.run_window(TEXT, "W", QS, 2, given=need)
    for r in rows:
        assert r["版"] == S.WINDOW_VERSION
        for m in S.METHODS:
            rec = r["点の記録"][m]
            assert rec["点の出所"] == S.SCORE_SOURCE[m]
            table = rec["順位表"]
            assert [t["順位"] for t in table] == list(range(1, len(table) + 1))
            pts = [t["点"] for t in table]
            assert pts == sorted(pts, reverse=True)
            for t in table:
                assert t["同点の数"] == pts.count(t["点"])
            for c, v in r["窓"][m].items():
                assert [x["位置"] for x in rec["窓"][c]] == v["窓"]
            assert [t["位置"] for t in table[:len(r["窓"][m][S.MODES[1]]["窓"])]] == r["窓"][m][S.MODES[1]]["窓"]
            for x in rec["窓"][S.MODES[2]][S.TOP:]:
                assert x["入った理由"].startswith("1 位の前後（距離 ")
    # 窓の選び方は記録の有無で変わらない
    st = S.new_state(TEXT, "W")
    ch = S.parse_work(TEXT, "W")
    while st["読了章"] < ch[-1]["章"]:
        S.read_next(st, ch)
    for m in S.METHODS:
        w1 = S.window(st, QS[-1]["text"], m, 2)
        w2 = S.window(st, QS[-1]["text"], m, 2)
        assert w1 == w2
        S.score_record(st, QS[-1]["text"], m, w1)
        assert S.window(st, QS[-1]["text"], m, 2) == w1
