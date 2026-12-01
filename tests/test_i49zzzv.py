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


def test_line_scores_use_near_words_only_when_asked():
    import numpy as np
    attr = AB.AttrBase(board())
    la = G.LineAttr(LINES, G.Vocab(LINES, attr))
    q = QS[0]["toks"]                                     # 金入れ・歩く。正解は行 0（財布・歩く）
    full, diff = la.scores(q, "全部の語"), la.scores(q, "違う語だけ")
    assert int(full.argmax()) == 0 and full[0] > 0.95     # 歩く はそのまま 1、金入れ は 財布 に近い
    assert int(diff.argmax()) in (0, 2) and diff[0] < full[0]      # 違う語だけ: 歩く は 走る（行 2）にも近い
    assert la.scores([("何処か", "NOUN", False)], "違う語だけ").max() == 0 and la.scores([("見知らぬ", "ADJ", False)], "全部の語").argmax() == 2
    same = la.scores(q, "同じ見出し語だけ")
    assert same[0] == 0.5 and same[2] == 0 and same[1] == 0   # 歩く だけがそのまま有る
    rare = la.scores(q, "全部の語", "珍しさ")
    assert int(rare.argmax()) == 0 and rare.shape == (15,)
    sw = G.LineAttr(LINES, G.Vocab(LINES, attr, swap=True)).scores([("金入れ", "NOUN", False)], "違う語だけ")
    assert int(sw.argmax()) != 0
    assert G.rank_desc(np.asarray([0.5, 0.9, 0.5, 0.1])).tolist() == [3, 1, 3, 4] and int(np.argmax(G.fuse(np.asarray([1., 0, 0]), np.asarray([1., 0.5, 0])))) == 0


def test_line_runner_outputs_ranks_without_words():
    import json
    rows = [("000001", 0, i, "".join(t[0] for t in LINES[i])) for i in range(15)]
    table = [dict(問ID="S1", 作品ID="000001", 正解行="0", 問い="金入れを持って歩く"), dict(問ID="S2", 作品ID="000001", 正解行="1", 問い="列車で何処かへ"), dict(問ID="S3", 作品ID="000001", 正解行="5", 問い="見知らぬ")]
    out = R.run_lines(rows, LINES, QS, table, AB.AttrBase(board()), picks=2)
    by = {m["検索"]: m for m in out["検索"]}
    assert len(out["検索"]) == 21 and by["見出し語・同じ重さ"]["全体"]["問い"] == 3 and by["属性・全部の語・同じ重さ"]["全体"]["一位"] >= 2 and by["文字 + 属性・全部の語・同じ重さ"]["全体"]["問い"] == 3
    assert out["問いごと"][0]["順位"]["属性・全部の語・同じ重さ"] == 1 and out["問いごと"][0]["上位"]["属性・全部の語・同じ重さ"][0] == "000001:0"
    assert "金入れ" not in json.dumps(out, ensure_ascii=False) and len(out["例"]) == 2


def test_pair_reach_scores_single_words_and_keeps_counts():
    attr = AB.AttrBase(board())
    voc = G.Vocab(LINES, attr)
    n = lambda *ws: [(w, "NOUN", False) for w in ws]
    pairs = [dict(id="S1", q=n("金入れ"), t=n("財布")), dict(id="S2", q=n("列車"), t=n("汽車")), dict(id="S3", q=n("金入れ", "持つ"), t=n("財布")),
             dict(id="S4", q=n("何処か"), t=n("山")), dict(id="S5", q=n("山"), t=n("知らない語")), dict(id="S6", q=n("川"), t=n("川"))]
    recs = G.pair_reach(pairs, voc, detail=True)
    assert [r["rank"] for r in recs[:2]] == [1, 1] and [r["cls"] for r in recs[2:]] == ["句どうし（採点しない）", "問いの語に項目が無い", "相方が棚の語に無い", "同じ見出し語"]
    s = G.pair_reach(pairs, voc, k=1)
    assert s["採点した対"] == 2 and s["一位"] == 2 and s["分け"]["相方が上に来る"] == 2 and sum(s["分け"].values()) == 6
    assert G.pair_reach(pairs, G.Vocab(LINES, attr, swap=True), k=1)["一位"] == 0
    out = R.run_pairs(LINES, [dict(問ID=p["id"]) for p in pairs], {f"対|{p['id']}|問": p["q"] for p in pairs} | {f"対|{p['id']}|本": p["t"] for p in pairs}, attr, k=1)
    assert out["そのまま"]["一位"] == 2 and len(out["対ごと"]) == 6 and "財布" not in str(out)


def test_fuse_abstain_ignores_a_side_without_any_cue():
    import numpy as np
    a = np.asarray([0.0, 0.9, 0.5, 0.0, 0.0], dtype=np.float32)        # 行 0 は、文字の手掛かりが無い
    b = np.asarray([0.9, 0.1, 0.0, 0.0, 0.2], dtype=np.float32)        # 行 0 は、属性では一位
    f = G.fuse_abstain(a, b)
    assert int(np.argmax(f)) == 0 and int(np.argmax(G.fuse(a, b))) == 1                       # 順位の平均では行 1 が勝つ。決まりを入れると、行 0 が勝つ
    assert f[3] == -6.0 and f[2] == -2.0 and f[4] == -G.rank_desc(b)[4]                       # どちらも無い行は一番下。片方だけの行は、その順位
    rows = [("000001", 0, i, "".join(t[0] for t in LINES[i])) for i in range(15)]
    table = [dict(問ID=q["id"], 作品ID="000001", 正解行=str(q["row"]), 問い="金入れを持って歩く") for q in QS]
    out = R.run_lines(rows, LINES, QS, table, AB.AttrBase(board()), picks=2, abstain=True)
    names = [m["検索"] for m in out["検索"]]
    assert sum("無い側は数えない" in n for n in names) == 3 and "決まりの働き" in out and "手掛かり" in out["問いごと"][0]
    assert "金入れ" not in __import__("json").dumps(out, ensure_ascii=False)
