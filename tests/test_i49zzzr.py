"""I49zzzr: 問い掛けが指す状態を読み、候補の状態と照らして選ぶ（作り物で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzr_cue_state as R  # noqa: E402

TOPICS = "甲乙丙丁戊己"
SAY = {"完了": "は全部済ませた", "中断": "はいったん止めた", "進行中": "は今ちょうど進めている", "何も無い": "と言えば空がきれい", "到着": "の所に今着いたよ", "言及のみ": "の所の話を聞いただけ"}
ASK = {"完了": "仕上がった方はどれ", "中断": "手を止めたのはどっち", "未完了": "まだ済んでない用はどれ", "進行中": "今も続けてるのはどれ", "訪問済み": "もう行った所はどこ", "未訪問": "まだ行ってない所はどこ"}
STATE_TRAIN = [(d, d + SAY[s], s) for d in TOPICS for s in SAY]
CUE_TRAIN = [(d, f"{d}の{ASK[c]}", c) for d in TOPICS for c in ASK]


def L(text, place="-"):
    return {"人物": "-", "場所": place, "物": "-", "目標": "-", "切れ目": False, "文": text}


def _world():
    """札は済ませた、箱は進めている。問い掛けだけが違う対。"""
    qs, aux = [], {}
    for k in range(3):
        for v, cue, ans in (("a", "仕上がった方はどれ", "A"), ("b", "まだ済んでない用はどれ", "B")):
            qid = f"{k}{v}"
            qs.append(dict(問=qid, 条件="合図切替", 履歴=[L("札" + SAY["完了"]), L("箱" + SAY["進行中"]), L("空" + SAY["何も無い"]), L(cue), L("うん")],
                           候補=dict(A=L("札の所へ"), B=L("箱の所へ")), 正解=ans))
            for i, (t, s) in enumerate((("札", "完了"), ("箱", "進行中"), ("-", "-"), ("-", "-"), ("-", "-")), 1):
                aux[(qid, "履歴", i)] = {"作業ID": t, "作業の状態": s, "対ID": f"P{k}"}
            aux[(qid, "候補A", 0)] = {"作業ID": "札", "対ID": f"P{k}"}
            aux[(qid, "候補B", 0)] = {"作業ID": "箱", "対ID": f"P{k}"}
    return qs, aux


def test_leave_topic_out_and_mixed_labels():
    r = R.loo_all(STATE_TRAIN, CUE_TRAIN)
    for name in r:
        for m, x in r[name]["本番"].items():
            assert x["当たりの割合"] == 1.0 and not x["取り違え"], (name, m)
        for m, x in r[name]["確かめの世界"].items():
            assert x["当たりの割合"] < 0.6, (name, m)


def test_two_conditions_solve_made_pairs():
    qs, aux = _world()
    r = R.measure(qs, aux, STATE_TRAIN, CUE_TRAIN)
    real = r["本番"]["採点用"]
    assert real[R.HUMAN]["両方当たり"] == 3 and real[R.TEXT]["両方当たり"] == 3
    assert real[R.HUMAN]["対ごと"]["P0"] == [1.0, 1.0]
    assert real[R.HUMAN + R.MAXTAG]["両方当たり"] == 3 and real[R.TEXT + R.MAXTAG]["両方当たり"] == 3
    assert r["行の状態の読み取り"]["当たりの割合"] == 1.0 and r["行の状態の読み取り"]["行"] == 18
    d = r["確かめの世界_混ぜ方ごとの両方当たり"]                 # 同じ対が 3 つの作り物なので、混ぜ方 1 つはくじ 1 本。並べて見る
    assert len(d[R.HUMAN]) == R.N_MIX and min(d[R.HUMAN]) < 3 and max(d["一番多い組の数"]) <= 2


def test_cand_states_update_and_place():
    q = dict(問="1", 履歴=[L("a"), L("b"), L("c"), L("d"), L("e")], 候補=dict(A=L("x", place="庫"), B=L("y", place="市")))
    aux = {("1", "履歴", 1): {"作業ID": "札", "作業の状態": "進行中"}, ("1", "履歴", 2): {"作業ID": "札", "作業の状態": "中断"},
           ("1", "履歴", 3): {"移動の状態": "到着", "現在地": "庫", "言及場所": "市"},
           ("1", "候補A", 0): {"作業ID": "札"}, ("1", "候補B", 0): {"作業ID": "-"}}
    fn = lambda i, row: R.human_line(row)
    assert R.cand_states(q, aux, "A", fn) == {"中断", "到着"}        # 作業は後の行で上書き。場所は着いた
    assert R.cand_states(q, aux, "B", fn) == {"到着"}                 # 同じ行に名前が出ると、着いた印が付く（結び付きが粗い所。作りの弱み）
    assert R.human_line({"作業の状態": "-", "移動の状態": "予定・提案"}) == {"言及のみ"}
    assert R.human_line({}) == {"何も無い"}


def test_cue_rows_picks_the_given_line():
    qs, aux = _world()
    r = R.measure(qs, aux, STATE_TRAIN, CUE_TRAIN, cue_rows=(-2,))
    assert r["本番"]["採点用"][R.HUMAN]["両方当たり"] == 3
    r = R.measure(qs, aux, STATE_TRAIN, CUE_TRAIN, cue_rows=(-1,))      # 「うん」だけを問い掛けと見ると、対の 2 問で同じ答えになる
    assert r["本番"]["採点用"][R.HUMAN]["両方当たり"] == 0


def test_cue_views_question_level():
    qs, aux = _world()
    r = R.cue_views(qs, aux, CUE_TRAIN)
    assert set(r) == {v[0] for v in R.VIEWS}
    for name, x in r.items():
        assert x["学びの中_題材を抜く"]["当たり"] == 36, name
        assert x["表"]["当たり"] == 6 and x["表"]["問の数"] == 6, name
        assert len(x["表"]["混ぜ方ごとの当たり"]) == R.N_MIX and min(x["表"]["混ぜ方ごとの当たり"]) < 6, name


def test_grams_n_and_diff_centers():
    assert R.grams_n("あいう", (2, 3)) == {"あい": 1, "いう": 1, "あいう": 1}
    cen = R.cents([R.grams_n("済んだ方", (2,)), R.grams_n("済んでない方", (2,))], ["完了", "未完了"], True)
    assert cen["完了"]["んだ"] > 0 > cen["未完了"]["んだ"] and abs(cen["完了"]["済ん"]) < 1e-9      # どちらにも出る並びは消える


def test_mixes_reject_bad_scrambles():
    """周期で並ぶ印: 混ざっていない並べ替え（元のまま、名前の付け替え）は捨てる。"""
    for per, n in ((6, 36), (4, 24), (2, 12)):
        ys = [f"s{i % per}" for i in range(n)]
        got = R.P.mixes(ys, 8)
        lim = max(2, (3 * n) // (2 * per * per))
        assert len(got) == 8, (per, n)
        for zs, same, top in got:
            assert sorted(zs) == sorted(ys) and top <= lim and same <= n * 0.7, (per, n, same, top)
    assert R.P.mix_quality(list("abab"), list("abab")) == (4, 2)


def test_cue_explain_shows_what_the_reading_rests_on():
    qs, _ = _world()
    r = R.cue_explain(qs, CUE_TRAIN)
    assert set(r) == {q["問"] for q in qs if q["条件"] != R.O.CONTROL}
    for x in r.values():
        assert x["読み"] == next(iter(x["状態ごとの近さ"])) and len(x["近い学びの文"]) == 3
        assert x["近い学びの文"][0]["近さ"] >= x["近い学びの文"][-1]["近さ"]
        assert all(k in x["問い掛けの文"] for ks in x["近さを作る組"].values() for k in ks)


def test_topic_weight_drops_single_topic_words():
    """1 つの題材の 1 文だけが持つ語（問いの形）に引かれる作り物。題材の重なりで重みを付けると、状態の言い方の方で読む。"""
    train = [("甲", "星の記録に済んだ物を書く", "完了"), ("乙", "粉の仕込みで済んだ物に丸", "完了"), ("丙", "潜る前に済んだ支度を言う", "完了"),
             ("甲", "雲で止めたのは、どの作業だった", "中断"), ("乙", "注文で止めた仕込みを聞く", "中断"), ("丙", "呼ばれて止めた点検を探す", "中断")]
    kind = "済んだのは、どの作業だった"
    q = dict(問="1", 条件="合図切替", 履歴=[L("x"), L(kind)])
    r = R.cue_topic([q], train, cue_rows=(-1,))
    assert r["そのまま"]["表の問い掛けの種類ごと"][kind]["読み"] == "中断"          # 「どの作業だった」に引かれる
    for name in ("題材の重なり・なだらか", "題材の重なり・2 つ以上"):
        x = r[name]
        assert x["表の問い掛けの種類ごと"][kind] == dict(問=["1"], 読み="完了", 状態ごとの近さ=x["表の問い掛けの種類ごと"][kind]["状態ごとの近さ"]), name
        assert x["表の問い掛けの種類ごと"][kind]["状態ごとの近さ"]["中断"] == 0.0 and x["学びの中_題材を抜く"]["当たり"] == 6, name
        assert x["残った組の数"]["中断"] < r["そのまま"]["残った組の数"]["中断"], name
    cen = R.cents_topic([R.grams_n("あい", (2,)), R.grams_n("あい", (2,)), R.grams_n("うえ", (2,))], ["s", "s", "s"], ["甲", "乙", "丙"], "soft")
    assert abs(cen["s"]["あい"] - (2 / 3) * 0.5) < 1e-9 and "うえ" not in cen["s"]


def _variants():
    return [("仕上", "1", "仕上がった物はどれ", "完了"), ("まだ", "1", "まだ済んでない物はどっち", "未完了"),
            ("仕上", "2", "片が付いたと言えるのは", "完了"), ("まだ", "2", "残してある用を教えて", "未完了")]


def _world_marked():
    qs, aux = _world()
    for q in qs:
        q["履歴"][-2] = L("「" + q["履歴"][-2]["文"] + "」と聞いた")
    return qs, aux


def test_apply_variant_swaps_only_the_cue_line():
    qs, _ = _world_marked()
    new = R.apply_variant(qs, _variants(), "1")
    assert new[0]["履歴"][-2]["文"] == "「仕上がった物はどれ」と聞いた" and new[1]["履歴"][-2]["文"] == "「まだ済んでない物はどっち」と聞いた"
    assert qs[0]["履歴"][-2]["文"].startswith("「仕上がった方")                       # 元は変えない
    assert [ln["文"] for ln in new[0]["履歴"][:3]] == [ln["文"] for ln in qs[0]["履歴"][:3]] and new[0]["正解"] == qs[0]["正解"]
    import pytest
    with pytest.raises(ValueError):
        R.apply_variant(qs, [("無い", "1", "x", "完了")], "1")


def test_variants_read_and_pairs_show_the_gain_from_added_examples():
    """版 1 は元の例の言い方に近い。版 2 は元の例に無い言い方で、足した例にだけ有る。"""
    qs, aux = _world_marked()
    add = [(d, f"{d}で{w}", c) for d in TOPICS for c, w in (("完了", "片が付いた物"), ("未完了", "残してある用"), ("中断", "棚に上げた物"), ("進行中", "手を動かしてる物"), ("訪問済み", "足を運んだ所"), ("未訪問", "これから向かう所"))]
    trains = {"元の例": CUE_TRAIN, "元と足した例": CUE_TRAIN + add}
    r = R.variants_read(_variants(), trains)
    assert r["元の例"]["版ごと"]["1"] == "2/2" and r["元の例"]["版ごと"]["2"] != "2/2"
    assert r["元と足した例"]["当たり"] == 4 and len(r["元と足した例"]["文ごと"]) == 4 and len(r["元の例"]["混ぜ方ごとの当たり"]) == R.N_MIX
    assert r["元と足した例"]["文ごと"][3]["近い学びの文"][0]["指す状態"] == "未完了"
    p = R.variants_pairs(qs, aux, _variants(), STATE_TRAIN, trains)
    assert p["元の例"]["元"]["両方当たり"] == 3 and p["元の例"]["1"]["両方当たり"] == 3
    assert p["元の例"]["2"]["両方当たり"] < 3 and p["元と足した例"]["2"]["両方当たり"] == 3


def test_repeat_sets_same_size_split():
    add = [(d, f"{d}{w}", c) for c in ("完了", "中断") for d in "甲乙丙丁" for w in ("い", "ろ")]
    r = R.repeat_sets(add)
    assert set(r) == {"言い方 1 つ目 × 全題材", "言い方 2 つ目 × 全題材", "全部の言い方 × 題材の前半", "全部の言い方 × 題材の後半"}
    assert all(len(v) == 8 for v in r.values())
    assert all(t.endswith("い") for _, t, _ in r["言い方 1 つ目 × 全題材"]) and {d for d, _, _ in r["全部の言い方 × 題材の後半"]} == {"丙", "丁"}


def test_neutral_lines_keep_state_only_after_learning_them():
    import i49zzzr_cue_state as R2
    old = [(d, t, y) for d in ("甲", "乙", "丙") for t, y in ((f"{d}の作業は全部終わったよ", "完了"), (f"{d}の作業は途中で止めたよ", "中断"))]
    neu = [(d, t, "何も無い") for d in ("甲", "乙", "丙") for t in ("うん、そうなんだね", f"この{d}の道具は使いやすいね")]
    k = R2.neutral_keep(old, neu)
    for m in k:
        assert k[m]["元の例だけ"]["残った"] == 0 and k[m]["元の例だけ"]["行"] == 6          # 学びに「何も無い」が無ければ、必ず何かの状態と読む
        assert k[m]["状態を変えない文を足す"]["残った"] == 6 and len(k[m]["状態を変えない文を足す"]["行ごと"]) == 6
    c = R2.neutral_cost(old, neu)
    for m in c:
        assert c[m]["足す前"]["行"] == 6 and c[m]["足した後"]["行"] == 6 and c[m]["足す前"]["何も無いと読み違えた"] == 0
        assert c[m]["足した後"]["当たり"] >= c[m]["足す前"]["当たり"] - 1


def test_neutral_control_relabels_without_adding_lines():
    import i49zzzr_cue_state as R2
    old = [(d, t, y) for d in ("甲", "乙", "丙") for t, y in ((f"{d}の作業は全部終わったよ", "完了"), (f"{d}の作業は途中で止めたよ", "中断"),
                                                              (f"{d}の所へ今から向かっている", "進行中"), (f"{d}の所にもう着いたよ", "到着"))]
    neu = [(d, t, "何も無い") for d in ("甲", "乙", "丙") for t in ("うん、そうなんだね", f"この{d}の道具は使いやすいね")]
    c = R2.neutral_control(old, neu)
    assert c == R2.neutral_control(old, neu)                                             # 乱数を使わない
    for m in c:
        assert c[m]["行"] == 6 and c[m]["付け替えた数の平均"] == 4.0 and len(c[m]["行ごと"]) == 6
    assert R2.neutral_control(old, neu[:2])["一番近い行"]["付け替えた数の平均"] == 0.0      # 他の題材に足す文が無ければ、付け替えない
    assert R2.neutral_control(old, neu[:2])["一番近い行"]["残った"] == 0


def test_neutral_compare_keeps_state_examples_common_and_splits_errors():
    import i49zzzr_cue_state as R2
    ds = ("甲", "乙", "丙")
    old = [(d, t, y) for d in ds for t, y in ((f"{d}の作業は全部終わったよ", "完了"), (f"{d}の作業は途中で止めたよ", "中断"))]
    n1 = [(d, t, "何も無い") for d in ds for t in ("うん、そうなんだね", f"この{d}の道具は使いやすいね")]
    n2 = [(d, t, "何も無い") for d in ds for t in ("今日は雨が降りそうだなあ", "もうすぐお昼の時間だなあ")]
    ev = [(d, t, y) for d in ds for t, y in ((f"{d}の作業はもう全部終わった", "完了"), ("ぜんぜん関係の無い言い方", "中断"))]
    c = R2.neutral_compare(old, {"相づち": n1, "雑談": n2}, ev)
    for m in c:
        assert list(c[m]) == ["元の例だけ", "相づちを足す", "雑談を足す"]
        assert c[m]["元の例だけ"]["足した数の平均"] == 0.0 and c[m]["相づちを足す"]["足した数の平均"] == 4.0 == c[m]["雑談を足す"]["足した数の平均"]
        assert c[m]["元の例だけ"]["状態を変えない文"]["相づち"]["保った"] == 0                 # 「何も無い」の例が無ければ、保てない
        assert c[m]["相づちを足す"]["状態を変えない文"]["相づち"]["保った"] == 6 and c[m]["雑談を足す"]["状態を変えない文"]["雑談"]["保った"] == 6
        for k in c[m]:
            s = c[m][k]["状態の有る文"]
            assert s["行"] == 6 == s["当たり"] + s["保ってしまった"] + s["取り違えた"] and None not in s["行ごと"]
            assert s["行ごと"][0::2] == ["完了"] * 3                                              # 学びに近い言い換えは、何を足しても読める


def test_paraphrase_gain_counts_moves_per_state():
    import json
    import i49zzzr_cue_state as R2
    ds = ("甲", "乙", "丙")
    old = [(d, t, y) for d in ds for t, y in ((f"{d}の作業は全部終わったよ", "完了"), (f"{d}の作業は途中で止めたよ", "中断"))]
    add = [(d, f"{d}の件はいったん棚上げにした", "中断") for d in ds]
    ev = [(d, t, y) for d in ds for t, y in ((f"{d}の方はひとまず棚上げだね", "中断"), (f"{d}の作業はもう全部終わった", "完了"))]
    r = R2.paraphrase_gain(old, add, ev)
    assert len(r["行ごと"]) == 6 and all(set(x) == {"題材の番号", "正解", "文の長さ", "読み", "一番大きい重なり"} for x in r["行ごと"])
    for cut in r["まとめ"]:
        for m in r["まとめ"][cut].values():
            assert m["元の例だけ"]["状態ごとの当たり"]["完了"] == "3 / 3" and m["言い換えを足す"]["状態ごとの当たり"]["完了"] == "3 / 3"
            assert m["言い換えを足す"]["状態ごとの当たり"]["中断"] == "3 / 3" and m["動き"]["中断"]["読めていたが外れた"] == 0     # 「棚上げ」は、足した例にしか無い言い方
            assert m["動き"]["中断"]["読めなかったが読めた"] == 3 - int(m["元の例だけ"]["状態ごとの当たり"]["中断"][0])
    assert "棚上げ" not in json.dumps(r, ensure_ascii=False)
    x = r["行ごと"][0]["一番大きい重なり"]
    assert x["全部の題材で学ぶ・言い換えを足す"]["近さ"] > x["全部の題材で学ぶ・元の例だけ"]["近さ"] and x["全部の題材で学ぶ・言い換えを足す"]["その行の状態"] == "中断"
