"""I49zzzq: 問い掛けがどの状態を指すかを読む（作り物の対で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzo_pairs as O  # noqa: E402
import i49zzzq_cue as Q  # noqa: E402

TRAIN = [(d, f"{d}は全部済ませた。完了だ", "完了") for d in "甲乙丙"] + [(d, f"{d}はいったん止めた。中断だ", "中断") for d in "甲乙丙"] \
    + [(d, f"{d}の所に今着いたよ", "到着") for d in "甲乙丙"] + [(d, f"{d}の所の話を聞いただけ", "言及のみ") for d in "甲乙丙"]


def L(text):
    return {"人物": "-", "場所": "-", "物": "-", "目標": "-", "切れ目": False, "文": text}


def _world(n=4):
    """札は完了、箱は中断。問い掛けだけが違う対: 「済ませた方」なら札、「止めた方」なら箱。"""
    qs, aux = [], {}
    for k in range(n):
        for v, cue, ans in (("a", "済ませた方を見よう", "A"), ("b", "止めた方を見よう", "B")):
            qid = f"{k}{v}"
            qs.append(dict(問=qid, 条件="合図切替", 履歴=[L("札を付ける"), L("箱に入れる"), L(cue), L("うん")], 候補=dict(A=L("札の所へ"), B=L("箱の所へ")), 正解=ans))
            for i, (t, st) in enumerate((("札", "完了"), ("箱", "中断"), ("-", "-"), ("-", "-")), 1):
                aux[(qid, "履歴", i)] = {"作業ID": t, "作業の状態": st, "対ID": f"P{k}"}
            aux[(qid, "候補A", 0)] = {"作業ID": "札", "対ID": f"P{k}"}
            aux[(qid, "候補B", 0)] = {"作業ID": "箱", "対ID": f"P{k}"}
    return qs, aux


def test_cue_reader_solves_made_pairs_and_table_cannot():
    qs, aux = _world()
    r = Q.measure(qs, aux, TRAIN)
    real, null = r["本番"]["採点用"], r["確かめの世界"]["採点用"]
    assert real[Q.CUE]["両方当たり"] == 4 and real[Q.CUE]["同点"] == 0
    assert real[O.TABLE]["両方当たり"] == 0 and real[O.TABLE]["片方だけ"] == 4      # 決まった選び方は、対の片方だけ
    assert null[Q.CUE]["両方当たり"] < 4
    assert real["状態の無い候補"] == 0


def test_cand_states_place():
    aux = {("1", "履歴", 1): {"移動の状態": "予定・提案", "移動先": "倉庫"}, ("1", "履歴", 2): {"移動の状態": "到着", "現在地": "庫"},
           ("1", "候補A", 0): {}, ("1", "候補B", 0): {}}
    assert Q.cand_states(aux, "1", 2, "候補A", "庫") == ["到着"]
    assert Q.cand_states(aux, "1", 2, "候補B", "倉庫") == ["言及のみ"]
    assert Q.cand_states(aux, "1", 2, "候補B", "市場") == []


def test_lean_is_centered():
    cen = {"完了": Q.K.grams("済ませた"), "中断": Q.K.grams("止めた")}
    w = Q.lean(cen, "済ませた方")
    assert abs(sum(w.values())) < 1e-9 and w["完了"] > 0 > w["中断"]


def _chain_world(n=4):
    """状態を文で言う対: 札は済ませた、箱は止めた。問い掛けは別の言い方（完了・中断）で指す。学び用の例は両方の言い方を持つ。
    問い掛けと履歴の行に同じ語が無いので、じかの重なりでは当たらない。"""
    qs, aux = [], {}
    for k in range(n):
        for v, cue, ans in (("a", "完了の方を見よう", "A"), ("b", "中断の方を見よう", "B")):
            qid = f"{k}{v}"
            qs.append(dict(問=qid, 条件="合図切替", 履歴=[L("札の山は全部済ませた"), L("箱の列はいったん止めた"), L(cue), L("うん")],
                           候補=dict(A=L("札の山へ戻る"), B=L("箱の列へ戻る")), 正解=ans))
            for i, t in enumerate(("札", "箱", "-", "-"), 1):
                aux[(qid, "履歴", i)] = {"作業ID": t, "作業の状態": "-", "対ID": f"P{k}"}
            aux[(qid, "候補A", 0)] = {"作業ID": "札", "対ID": f"P{k}"}
            aux[(qid, "候補B", 0)] = {"作業ID": "箱", "対ID": f"P{k}"}
    return qs, aux


def _chain_train():
    """題材ごとに同じ順の 4 状態（本物の学び用の例と同じ並び）。同じ状態でも、題材によって言い方が 2 通り有る。
    2 通りの言い方は 1 つの文には一緒に出ないので、つなぐには「同じ状態の文」という印のまとまりが要る。"""
    two = {"完了": ("全部済ませた", "もう完了だ"), "中断": ("いったん止めた", "まだ中断だ"), "到着": ("今着いたよ", "到着しました"), "言及のみ": ("話を聞いただけ", "名前が出たのみ")}
    return [(d, f"{d}{two[st][k % 2]}", st) for k, d in enumerate("甲乙丙丁戊己") for st in ("完了", "中断", "到着", "言及のみ")]


def test_chain_solves_made_pairs_without_state_labels():
    qs, aux = _chain_world()
    r = Q.measure_chain(qs, aux, _chain_train())
    for hk in r:
        real, same, null = (r[hk][w]["採点用"] for w in ("本番", "確かめの世界・名前の付け替え", "確かめの世界・混ぜる"))
        assert real[Q.CHAIN_HUMAN]["両方当たり"] == 4, hk
        assert real[Q.CHAIN_TEXT]["両方当たり"] == 4, hk
        assert same == real, hk                                # 状態の名前を付け替えても、この形は変わらない
        assert null[Q.CHAIN_TEXT]["両方当たり"] < 4 and null[Q.CHAIN_HUMAN]["両方当たり"] < 4, hk
        assert real[Q.CHAIN_DIRECT]["両方当たり"] == 0, hk      # 同じ語が無いので、状態の言い方を通さないと当たらない


def test_mix_breaks_classes_where_rotate_only_renames():
    ys = ["完了", "中断", "到着", "言及のみ"] * 6               # 題材ごとに同じ順で並ぶ表
    rot, mx = Q.P.rotate(ys), Q.P.mix(ys)
    assert sorted(mx) == sorted(ys)
    assert len({(a, b) for a, b in zip(ys, rot)}) == 4          # rotate は名前の付け替え（元の印 1 つに、先の印 1 つ）
    assert len({(a, b) for a, b in zip(ys, mx)}) > 4            # mix は、同じ印の文が別々の印へ行く
