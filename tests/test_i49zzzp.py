"""I49zzzp: 文から状態を読んで、状態の表に入れる（作り物の対で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzp_state_text as P  # noqa: E402
from test_i49zzzo import _world  # noqa: E402


def test_fit_guess_and_empty():
    m = P.fit(["全部付いた", "全部入れた", "途中まで", "入れかけ"], ["完了", "完了", "進行中", "進行中"])
    assert P.guess(m, "全部しまった") == "完了" and P.guess(m, "まだ途中") == "進行中"
    assert P.guess(P.fit([], []), "何か") is None


def test_rotate_is_a_permutation_and_moves():
    xs = list(range(10))
    r = P.rotate(xs)
    assert sorted(r) == xs and all(a != b for a, b in zip(xs, r))


def test_text_state_solves_made_pairs_and_null_falls():
    qs, aux = _world()
    for m in P.METHODS:
        _check(P.measure(qs, aux)[m])


def _check(r):
    real, null = r["本番"], r["確かめの世界"]
    assert real["採点用"]["状態の表"]["両方当たり"] == 6
    assert real["採点用"][P.TEXT]["両方当たり"] == 6          # 状態の言い方が対をまたいで同じなので、当たる
    w = "作業の状態"
    assert real["状態の当たり"][w]["当たりの割合"] > null["状態の当たり"][w]["当たりの割合"]
    assert null["採点用"][P.TEXT]["両方当たり"] < 6
    assert real["状態の当たり"][w]["行"] == 72


def test_pred_only_replaces_state_columns():
    qs, aux = _world(2)
    pred, _ = P.predict(qs, aux)
    assert all(set(v) == set(P.COLS) for v in pred.values())


def test_near_and_center_have_no_small_class_pull():
    """見た事の無い文で、行の少ない状態へ寄らない（出やすさの比は寄る）。"""
    texts = ["あいうえお"] * 9 + ["かきくけこ"]
    ys = ["多い"] * 9 + ["少ない"]
    tg = [P.K.grams(x) for x in texts]
    assert P.guess_near(tg, ys, "さしすせそ") == "多い"
    assert P.guess_center(P.centers(tg, ys), "さしすせそ") == "多い"


def test_breakdown_by_condition_and_confusion():
    qs, aux = _world()
    r = P.measure(qs, aux)[P.METHODS[2]]["本番"]
    by = r["採点用"][P.TEXT]["条件ごと"]
    assert by == {"未完了に戻る": dict(問の数=12, 当たり=12, 同点=0, 外れ=0, 対の数=6, 両方当たり=6)}
    cf = r["状態の当たり"]["作業の状態"]["取り違え"]
    assert sum(cf.values()) == 72 and cf["完了→完了"] == 12


def test_views_from_conllu(tmp_path):
    """働きの語に状態が出る作り物: 働きの語だけで当たり、内容語だけでは当たらない。"""
    qs, aux = _world()
    lines = []
    for q in qs:
        for i in range(1, len(q["履歴"]) + 1):
            st = aux[(q["問"], "履歴", i)]["作業の状態"]
            aux_tok = {"完了": "た", "進行中": "ている"}.get(st, "ね")  # 数えが空の行は、一番多い状態を答える作りなので、印を置く
            lines.append(f"# sent_id = {q['問']}|履歴|{i}")
            lines.append("1\t札\t札\tNOUN")
            if aux_tok:
                lines.append(f"2\t{aux_tok}\t{aux_tok}\tAUX")
            lines.append("3\t。\t。\tPUNCT")
            lines.append("")
    p = tmp_path / "x.conllu"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sents = P.read_conllu(str(p))
    assert len(sents) == 72 and ("。", "PUNCT") not in sents["0a|履歴|1"]
    w = "作業の状態"
    f = P.measure(qs, aux, P.view("働きの語だけ", sents))["群の真ん中"]["本番"]
    c = P.measure(qs, aux, P.view("内容語だけ", sents))["群の真ん中"]["本番"]
    assert f["状態の当たり"][w]["当たりの割合"] == 1.0 and f["採点用"][P.TEXT]["両方当たり"] == 6
    assert c["状態の当たり"][w]["当たりの割合"] <= 0.5 and c["採点用"][P.TEXT]["両方当たり"] == 0


def test_transfer_from_other_topics():
    train = []
    for d in ("甲", "乙", "丙"):
        train += [(d, f"{d}は全部済ませた", "完了"), (d, f"{d}はいったん止めた", "中断"), (d, f"{d}の所に今着いたよ", "到着"), (d, f"{d}の所の話を聞いた", "言及のみ")]
    L = lambda t: {"人物": "-", "場所": "-", "物": "-", "目標": "-", "切れ目": False, "文": t}
    qs = [dict(問="1", 条件="x", 履歴=[L("札は全部済ませた"), L("箱はいったん止めた"), L("倉庫に今着いたよ"), L("市場の話を聞いた"), L("うん")], 候補=dict(A=L("a"), B=L("b")), 正解="A")]
    aux = {("1", "履歴", 1): {"作業の状態": "完了"}, ("1", "履歴", 2): {"作業の状態": "中断"}, ("1", "履歴", 3): {"移動の状態": "到着"},
           ("1", "履歴", 4): {"移動の状態": "予定・提案"}, ("1", "履歴", 5): {"作業の状態": "-", "移動の状態": "-"}}
    assert [y for _, y in P.targets(qs, aux)] == ["完了", "中断", "到着", "言及のみ"]
    r = P.transfer(train, qs, aux)
    assert r["表の状態の有る行"] == 4 and r["学びの文"] == 12
    for m in P.METHODS[1:]:
        x = r["当て方"][m]
        assert x["本番"]["表へ"]["当たりの割合"] == 1.0 and x["本番"]["学びの中_題材を抜く"]["当たりの割合"] == 1.0
        assert x["確かめの世界"]["表へ"]["当たりの割合"] < 1.0
