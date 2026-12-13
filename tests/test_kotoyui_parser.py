"""解析の口 v0.1（intervention/kotoyui_parser.py）と道具の確かめ（GiNZA は読み込まない。架空の語と代わりの中身）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_parser as P  # noqa: E402
import kotoyui_parser_run as R  # noqa: E402

A = [(1, '丙', 'NOUN', 3, 'nsubj', '丙'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, 'どこ', 'PRON', 0, 'ROOT', 'どこ')]
B = [(1, '丙', 'NOUN', 3, 'obl', '丙'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, 'どこ', 'PRON', 0, 'ROOT', 'どこ')]
C = [(1, '丙は', 'NOUN', 2, 'nsubj', '丙は'), (2, 'どこ', 'PRON', 0, 'ROOT', 'どこ')]


def fake(table):
    def make():
        def parse(text, sents=False):
            return [list(table[text])] if sents else list(table[text])
        return parse
    return make


def test_default_is_ginza_and_names():
    assert P.DEFAULT == "GiNZA" and "GiNZA" in P.names()


def test_make_picks_registered_and_env(monkeypatch, tmp_path):
    P.register("試し甲", fake({"丙はどこ": A}))
    try:
        monkeypatch.delenv(P.ENV_LOG, raising=False)
        assert P.make("試し甲")("丙はどこ") == A
        monkeypatch.setenv(P.ENV_NAME, "試し甲")
        assert P.make()("丙はどこ") == A
    finally:
        P._MAKERS.pop("試し甲")


def test_log_keeps_output_and_writes_once(monkeypatch, tmp_path):
    P.register("試し甲", fake({"丙はどこ": A}))
    try:
        log = tmp_path / "控え.jsonl"
        parse = P.make("試し甲", log=str(log))
        assert parse("丙はどこ") == A and parse("丙はどこ") == A
        assert parse("丙はどこ", sents=True) == [A]
        rows = P.read_log(str(log))
        assert [(r["口"], r["文"], r["分け"]) for r in rows] == [("試し甲", "丙はどこ", False), ("試し甲", "丙はどこ", True)]
        assert [tuple(x) for x in rows[0]["語"]] == A
        assert R.count(rows) == dict(行=2, 違う文=1, 語=6, 中身ごとの行={"試し甲": 2})
        monkeypatch.setenv(P.ENV_LOG, str(tmp_path / "札.jsonl"))
        P.make("試し甲")("丙はどこ")
        assert len(P.read_log(str(tmp_path / "札.jsonl"))) == 1
        P.make("試し甲", log="")("丙はどこ")
        assert len(P.read_log(str(tmp_path / "札.jsonl"))) == 1
    finally:
        P._MAKERS.pop("試し甲")


def test_compare_and_score():
    assert P.compare(A, A) == dict(語=3, 切れ目の違い=False, 一致={c: 3 for c in P.COLUMNS}, 全欄=3)
    r = P.compare(A, B)
    assert r["一致"]["掛かり方"] == 2 and r["一致"]["品詞"] == 3 and r["全欄"] == 2 and not r["切れ目の違い"]
    assert P.compare(A, C) == dict(語=3, 切れ目の違い=True, 一致={c: 0 for c in P.COLUMNS}, 全欄=0)
    s = P.score([(A, A), (A, B), (A, C)])
    assert (s["文"], s["語"], s["切れ目の違う文"], s["全欄"], s["全部合った文"]) == (3, 9, 1, 5, 1)
    assert s["一致"]["掛かり方"] == 5


def test_rescore_uses_log_as_teacher():
    rows = [{"口": "GiNZA", "文": "丙はどこ", "分け": False, "語": [list(x) for x in A]},
            {"口": "GiNZA", "文": "丙はどこ", "分け": False, "語": [list(x) for x in A]},
            {"口": "GiNZA", "文": "丙はどこ", "分け": True, "語": [[list(x) for x in A]]}]
    res = R.rescore(rows, fake({"丙はどこ": B})(), "試し乙")
    assert res["合計"]["文"] == 1 and res["合計"]["全欄"] == 2 and res["生徒"] == "試し乙"


def test_due_and_misses():
    assert P.due(P.LAST_CHECK + P.CHECK_EVERY - 1)["過ぎた"] is False
    assert P.due(P.LAST_CHECK + P.CHECK_EVERY)["過ぎた"] is True
    assert [m["節"] for m in P.MISSES] == [265, 339, 341, 342, 353]


def test_shiori_make_parse_goes_through_mouth(monkeypatch):
    import i49zzzzz_shiori_run as S
    P.register("試し甲", fake({"丙はどこ": A}))
    try:
        monkeypatch.setenv(P.ENV_NAME, "試し甲")
        monkeypatch.delenv(P.ENV_LOG, raising=False)
        assert S.make_parse()("丙はどこ") == A
    finally:
        P._MAKERS.pop("試し甲")
