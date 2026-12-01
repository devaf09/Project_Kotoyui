"""I49zzzv: 語板の属性で、問いの語から正解の行の語を引く（作り物の語板と行で確かめる）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import i49m_attr_base as AB  # noqa: E402
import i49zzzv_word_gate as G  # noqa: E402
import i49zzzv_word_gate_run as R  # noqa: E402


def board():
    w = lambda name, pos, **a: dict(name=name, pos=pos, attrs={"種類": a})
    out = [w("財布", "名詞", 持ち物=1.0, 金=0.8), w("金入れ", "名詞", 持ち物=0.9, 金=1.0), w("汽車", "名詞", 乗り物=1.0), w("列車", "名詞", 乗り物=0.9, 長い=0.3),
           w("歩く", "動詞", 動き=1.0), w("走る", "動詞", 動き=0.9, 速い=0.5), w("山", "名詞", 場所=1.0, 高い=0.6), w("川", "名詞", 場所=1.0, 水=0.7)]
    return out + [w(f"物{i}", "名詞", **{f"属{i}": 1.0, f"属{i + 1}": 0.2 * (i % 3)}) for i in range(12)]


LINES = {0: [("財布", "NOUN", False), ("歩く", "VERB", False)], 1: [("汽車", "NOUN", False), ("山", "NOUN", False)], 2: [("川", "NOUN", False), ("走る", "VERB", False), ("見知らぬ", "ADJ", False)]}
LINES.update({3 + i: [(f"物{i}", "NOUN", False)] for i in range(12)})
QS = [dict(id="S1", row=0, toks=[("金入れ", "NOUN", False), ("歩く", "VERB", False)]), dict(id="S2", row=1, toks=[("列車", "NOUN", False), ("何処か", "NOUN", False)]),
      dict(id="S3", row=5, toks=[("見知らぬ", "ADJ", False)])]


def test_coverage_counts_types_and_tokens():
    c = G.coverage(LINES, AB.AttrBase(board()))
    assert c["全体"]["種類"] == 19 and c["全体"]["項目の有る種類"] == 18 and c["品詞ごと"]["ADJ"]["項目の有る種類"] == 0
    assert c["品詞ごと"]["VERB"]["延べ"] == 2


def test_reach_finds_near_word_and_classes():
    attr = AB.AttrBase(board())
    voc = G.Vocab(LINES, attr)
    recs = G.reach(QS, LINES, voc, detail=True)
    by = {(r["id"], r["word"][0]): r for r in recs}
    assert ("S1", "歩く") not in by                       # 正解の行にも有る語は見ない
    assert by[("S1", "金入れ")]["rank"] == 1 and by[("S1", "金入れ")]["partner"][0] == "財布"
    assert by[("S2", "列車")]["rank"] == 1 and by[("S2", "何処か")]["cls"] == "項目が無い" and by[("S3", "見知らぬ")]["cls"] == "項目が無い"
    s = G.reach(QS, LINES, voc)
    assert s["分け"]["相方が上に来る"] == 2 and s["分け"]["項目が無い"] == 2 and s["相方が上に来る語を持つ問い"] == 2 and s["項目の有る語を持たない問い"] == 1


def test_shift_and_swap_break_the_reach():
    attr = AB.AttrBase(board())
    voc, swp = G.Vocab(LINES, attr), G.Vocab(LINES, attr, swap=True)
    assert sorted(G.golden_perm(18).tolist()) == list(range(18)) and all(i != j for i, j in enumerate(G.golden_perm(18).tolist()))
    far = [r["rank"] for r in G.reach(QS, LINES, voc, shift=1, k=1, detail=True) if r["rank"] is not None]
    assert far and min(far) > 1
    sw = [r["rank"] for r in G.reach(QS, LINES, swp, k=1, detail=True) if r["rank"] is not None]
    assert sw and min(sw) > 1


def test_runner_keeps_words_out_of_numbers():
    import json
    out, ex = R.run(LINES, QS, AB.AttrBase(board()), k=1, picks=3)
    txt = json.dumps(out, ensure_ascii=False)
    assert "金入れ" not in txt and "財布" not in txt and len(ex) == 3 and out["語だけで引く"]["そのまま"]["分け"]["相方が上に来る"] == 2
    assert len(out["問いごと"]) == 3 and out["語だけで引く"]["属性を入れ替えた"]["分け"]["相方が上に来る"] == 0
