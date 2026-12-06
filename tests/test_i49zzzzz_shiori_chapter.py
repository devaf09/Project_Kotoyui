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
