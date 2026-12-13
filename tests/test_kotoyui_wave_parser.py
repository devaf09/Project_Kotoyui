"""波の解析 v0.1 の確かめ（架空の語、GiNZA を使わない）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_parser as P  # noqa: E402
import kotoyui_wave_parser as WP  # noqa: E402

A = [(1, '丙', 'NOUN', 3, 'obj', '丙'), (2, 'を', 'ADP', 1, 'case', 'を'), (3, '開ける', 'VERB', 0, 'ROOT', '開け'), (4, '。', 'PUNCT', 3, 'punct', '。')]
B = [(1, '丁', 'NOUN', 3, 'obj', '丁'), (2, 'を', 'ADP', 1, 'case', 'を'), (3, '閉める', 'VERB', 0, 'ROOT', '閉め'), (4, '。', 'PUNCT', 3, 'punct', '。')]


def test_lemma_rule_round_trip():
    for form, lemma in (("開け", "開ける"), ("読み", "読む"), ("を", "を"), ("した", "する")):
        assert WP.apply_rule(form, WP.lemma_rule(form, lemma)) == lemma


def test_waves_are_fixed_and_complex64():
    w1, w2 = WP.Waves(64), WP.Waves(64)
    assert (w1.word("丙を") == w2.word("丙を")).all() and w1.word("丙").dtype.name == "complex64"


def test_learns_and_reads_back_same_sentence():
    wp = WP.WaveParser(segment=lambda s: [t[5] for t in A], dim=256)
    wp.learn(A)
    wp.learn(B)
    out = wp.parse("丙を開けて。")
    assert out == A
    assert wp.size() == dict(例=8, 札=4)
    _, rec = wp.read([t[5] for t in B])
    assert all(r["選んだ順位"] == 1 for r in rec) and all(1 <= r["候補の数"] <= WP.TOP for r in rec)
    assert P.score([(A, out)])["全部合った文"] == 1


def test_material_and_split():
    import kotoyui_wave_parser_run as R
    sents = R.material(["# 見出し", "| 表 | です |", "- 一つ目の文はここです。二つ目の文もここに在ります。", "短い。"])
    assert sents == ["一つ目の文はここです。", "二つ目の文もここに在ります。"]
    tr, te = R.split(list("abcdefghij"))
    assert te == ["e", "j"] and len(tr) == 8


def test_nearest_mode_ignores_label_counts():
    wp = WP.WaveParser(segment=None, dim=256, mode="nearest")
    for _ in range(5):
        wp.learn(B)
    wp.learn(A)
    out, rec = wp.read([t[5] for t in A])
    assert out == A
    sums = WP.WaveParser(segment=None, dim=256)
    assert sums.mode == "sum"
