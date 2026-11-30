"""I49zzzo: 履歴だけが違う対（作り物の対で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzo_pairs as O  # noqa: E402


def L(text, obj="-", goal="-", place="-"):
    return {"人物": "-", "場所": place, "物": obj, "目標": goal, "切れ目": False, "文": text}


def _pair(k, done_first):
    """2 つの作業。片方が完了。最後の 2 行と候補は同じ。正解は、終わっていない方。"""
    qid = f"{k}{'a' if done_first else 'b'}"
    hist = [L(f"札{k}を付ける", "札", "付ける"), L(f"箱{k}に入れる", "箱", "入れる"),
            L("札は全部付いた" if done_first else "札は途中まで", "札", "付ける"), L("箱は入れかけ" if done_first else "箱は全部入れた", "箱", "入れる"),
            L("まだ終わってない方をやろう"), L("うん")]
    q = dict(問=qid, 条件="未完了に戻る", 履歴=hist, 候補=dict(A=L("札を付けよう", "札", "付ける"), B=L("箱に入れよう", "箱", "入れる")), 正解="B" if done_first else "A")
    aux = {}
    for i, (t, st) in enumerate((("札", "進行中"), ("箱", "進行中"), ("札", "完了" if done_first else "進行中"), ("箱", "進行中" if done_first else "完了"), ("-", "-"), ("-", "-")), 1):
        aux[(qid, "履歴", i)] = {"作業ID": t, "作業の状態": st, "対ID": f"P{k}"}
    aux[(qid, "候補A", 0)] = {"作業ID": "札", "対ID": f"P{k}"}
    aux[(qid, "候補B", 0)] = {"作業ID": "箱", "対ID": f"P{k}"}
    return q, aux


def _world(n=6):
    qs, aux = [], {}
    for k in range(n):
        for d in (True, False):
            q, a = _pair(k, d)
            qs.append(q)
            aux.update(a)
    return qs, aux


def test_state_table_solves_pairs_and_last_line_cannot():
    qs, aux = _world()
    r = O.measure(qs, aux)["採点用"]["読み方"]
    assert r["状態の表"]["当たり"] == 1.0 and r["状態の表"]["両方当たり"] == 6 and r["状態の表"]["対の数"] == 6
    assert r["前の行だけ"]["両方当たり"] == 0                    # 最後の行は 2 問で同じなので、両方には当たれない
    assert r["席ごとの最新の値"]["両方当たり"] == 0
    assert r["前の行だけ（文）"]["両方当たり"] == 0


def test_table_score_arrival():
    aux = {("1", "履歴", 1): {"移動の状態": "予定・提案", "移動先": "倉庫", "作業ID": "-", "作業の状態": "-"},
           ("1", "履歴", 2): {"移動の状態": "到着", "移動先": "-", "現在地": "庫", "作業ID": "-", "作業の状態": "-"},
           ("1", "候補A", 0): {"作業ID": "-"}, ("1", "候補B", 0): {"作業ID": "-"}}
    assert O.table_score(aux, "1", 2, "候補A", "庫") == 1.0 and O.table_score(aux, "1", 2, "候補B", "倉庫") == 0.0


def test_control_pairs_reported_apart():
    qs, aux = _world(2)
    for q in qs[:2]:                                          # 初めの対を、観測が同じ対照にする
        q["条件"] = O.CONTROL
        q["履歴"] = qs[0]["履歴"]
        for i in range(1, 7):
            aux[(q["問"], "履歴", i)] = dict(aux[(qs[0]["問"], "履歴", i)], 対ID="P0")
    r = O.measure(qs, aux)
    assert r["対照"]["問の数"] == 2 and r["採点用"]["問の数"] == 2
    assert r["対照"]["読み方"]["状態の表"]["両方当たり"] == 0
