"""I49zzzzz 段 2: 別の書き手の会話で、対象の受け渡しを見る（作り物で確かめる）。"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools"), HERE]
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_task_reference as R  # noqa: E402
import i49zzzzz_writer_reference as W  # noqa: E402
from test_i49zzzzz_task_reference import bare, plain, surf, train  # noqa: E402


def test_utterances_handle_three_shapes():
    assert W.utterances("A：橋は？ ／ B：直した") == [("A", "橋は？"), ("B", "直した")]
    assert W.utterances("店長：橋は？／佐藤：うん／店長：門は") == [("店長", "橋は？"), ("佐藤", "うん"), ("店長", "門は")]
    assert W.utterances("A：橋 / B：1/2 だけ") == [("A", "橋"), ("B", "1／2 だけ")]                # 印の無い片は前に繋ぐ


def conv(i, group, us, cands, tgt, state):
    h = " ／ ".join(f"{w}：{surf(t)}" for w, t in us)
    return dict(ID=i, 群=group, 候補=cands, 照会対象=tgt if tgt else cands[0], 正解対象=tgt or R.UNDECIDABLE, 正解状態=state if tgt else R.UNDECIDABLE,
                履歴=h, 履歴の語=us[0][1], 発話=[(w, surf(t), t) for w, t in us])


def world():
    x, y = "橋", "門"
    out = []
    # 一致: 最後に名前が出るのが、最終返答の対象。 不一致: 最後に名前が出るのは別の作業（割り込みで出る）。
    out.append(conv("c1", "相づち・一致", [("A", plain([y, "は", "、", x, "は"])), ("B", bare("直す", "中断"))], [x, y], x, "中断"))
    out.append(conv("c2", "割り込み・不一致", [("A", plain([x, "は"])), ("C", plain([y, "も"])), ("B", bare("直す", "完了"))], [x, y], x, "完了"))
    out.append(conv("c3", "相づち・一致", [("A", plain([x, "と", y, "、", y, "は"])), ("B", plain(["うん"])), ("A", plain(["うん"])), ("B", bare("閉める", "進行中"))], [x, y], y, "進行中"))
    out.append(conv("u1", "不明", [("A", plain([x, "と", y, "は"])), ("B", bare("直す", "完了"))], [x, y], None, None))
    return out


def test_pick_target_rules():
    w = world()
    assert W.pick_target(w[0], "直近名") == ("橋", 1) and W.pick_target(w[1], "直近名") == ("門", 2)
    assert W.pick_target(w[0], "直前の対象・新しい方") == ("橋", 1)
    assert W.pick_target(w[1], "直前の対象・新しい方") == ("橋", 1)                               # 割り込みの話し手は尋ねる側ではない
    assert W.pick_target(w[2], "直前の対象・新しい方") == (T.NO_CLUE, None)                      # 直前の尋ねる側が相づちだけ
    assert W.pick_target(w[3], "直前の対象・一つだけ") == (R.UNDECIDABLE, None)


def test_measure_counts_by_group():
    res = W.measure(train(), world())
    t = res["対象を当てる"]
    assert t["直近名"]["相づち・一致"]["当たり"] == 2 and t["直近名"]["割り込み・不一致"]["当たり"] == 0
    assert t["直前の対象・新しい方"]["割り込み・不一致"]["当たり"] == 1 and t["直前の対象・一つだけ"]["対"]["不明で保留できた"] == "1 / 1"
    s = res["状態を読む"]
    assert s["対象を渡して最終発話を読む"]["対"]["解ける会話の当たり"] == "3 / 3"
    assert s["直前の対象・新しい方"]["割り込み・不一致"]["当たり"] == 1
    assert s["直前の対象・新しい方"]["相づち・一致"]["根拠にした発話"] == {"最終発話": 1, "2 つ前": 1}       # run148 の決め方は、引き継いだ最初の答え（相づち）を読む
    assert s["直前の対象・新しい方"]["相づち・一致"]["当たり"] == 1
    assert len(res["行ごと"]) == 4 and all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "直す"))


def test_runner_load_and_check(tmp_path):
    import i49zzzzz_writer_reference_run as RUN
    cards = [dict(カード="W01", 場面="s", 作業A="橋", 作業B="門", 最終返答の対象="A", 最終返答が伝える状態="完了", 最後に名が出る作業="門", 間に入る発話="割り込み"),
             dict(カード="U01", 場面="s", 作業A="橋", 作業B="門", 最終返答の対象="特定不能", 最終返答が伝える状態="完了", 最後に名が出る作業="門", 間に入る発話="相づち")]
    p = tmp_path / "w.tsv"
    p.write_text("ID\t履歴\t照会対象\nW01\tA：橋は ／ C：門も ／ B：直した\t橋\nU01\tA：橋と門 ／ B：一つ直した\t橋\n", encoding="utf-8")
    rows = RUN.load([str(p)], cards)
    assert [r["群"] for r in rows] == ["割り込み・不一致", "不明"] and rows[1]["正解状態"] == R.UNDECIDABLE and rows[0]["正解対象"] == "橋"
    c = RUN.check(rows, cards)
    assert c["発話の数"] == {2: 1, 3: 1} and c["印の無い発話"] == 0 and c["照会対象が決まりと合う"] == 2
    new = [dict(カード="Q01", 場面="s", 古い問いの対象="橋", もう一つの作業="門", 間の発話="新しい問い", 最終返答の対象="門", 最終返答の状態="中断", 人数="3", 問いの表記="？"),
           dict(カード="Q02", 場面="s", 古い問いの対象="橋", もう一つの作業="門", 間の発話="相づち", 最終返答の対象="不明", 最終返答の状態="完了", 人数="2", 問いの表記="無し")]
    p2 = tmp_path / "w2.tsv"
    p2.write_text("ID\t履歴\t照会対象\nQ01\tA：橋は？／C：門は？／B：止めた\t門\nQ02\tA：橋と門は／B：直した\t橋\n", encoding="utf-8")
    rows = RUN.load([str(p2)], new)
    assert [r["群"] for r in rows] == ["新しい問い→新しい問い", "不明"] and rows[0]["候補"] == ["橋", "門"] and rows[1]["候補"] == ["門", "橋"]
    assert RUN.check(rows, new)["照会対象が決まりと合う"] == 2


def test_dump_has_no_text():
    import i49zzzzz_writer_reference_run as RUN
    tab = T.Table([(T.feats(t["言い方の語"]), t["状態"]) for t in train()])
    d = RUN.dump(world(), tab)
    assert d[1]["発話"][1]["名"] == "B" and d[1]["対象"] == "A" and d[3]["対象"] == "不"
    assert all(w not in json.dumps(d, ensure_ascii=False) for w in ("橋", "門", "直す"))


def q(words):
    """plain と同じだが、「？」を記号にする。"""
    return [(i, w, "PUNCT" if w in "？。、" else ("NOUN" if len(w) > 1 or w not in "とをはも" else "ADP"), 0, "dep", w) for i, w in enumerate(words, 1)]


def test_board_pick_cases():
    x, y = "橋", "門"
    mk = lambda us: conv("b", "g", us, [x, y], x, "完了")                                       # noqa: E731
    # 問いの区間の名前を取る（最後に出た名前ではない）
    assert W.board_pick(mk([("A", q([x, "は", "？", y, "は", "後", "。"])), ("B", q(["うん"])), ("A", q(["うん"])), ("B", bare("直す", "完了"))])) == (x, 1)
    # 2 つの名前が同じ問いに並ぶ → 特定不能
    assert W.board_pick(mk([("A", q([x, "と", y, "は", "？"])), ("B", bare("直す", "完了"))]))[0] == R.UNDECIDABLE
    # 割り込みの問いに尋ねた側が名前で答えたら閉じ、古い問いへ戻る
    c = mk([("A", q([x, "は", "？"])), ("B", q([y, "は", "？"])), ("A", q([y, "は", "まだ", "。"])), ("B", bare("直す", "完了"))])
    assert W.board_pick(c) == (x, 1)
    # 「？」が無い会話は、名前の出た最後の区間
    assert W.board_pick(mk([("A", q([y, "は", "後", "。", x, "を", "頼む", "。"])), ("B", bare("直す", "完了"))])) == (x, 1)
    # 自分が尋ねた問いには答えない
    assert W.board_pick(mk([("B", q([x, "は", "？"])), ("A", q(["うん"])), ("B", bare("直す", "完了"))]))[0] == T.NO_CLUE


def test_asked_uses_clause_of_question():
    x, y = "橋", "門"
    # 「門を閉めて、橋はどう？」: 門は「閉める」の節、橋は区間の終わりと同じ節（述語が無い側）
    toks = [(1, y, "NOUN", 3, "obj", y), (2, "を", "ADP", 1, "case", "を"), (3, "閉める", "VERB", 6, "advcl", "閉めて"), (4, "、", "PUNCT", 3, "punct", "、"),
            (5, x, "NOUN", 7, "nsubj", x), (6, "は", "ADP", 5, "case", "は"), (7, "どう", "ADV", 0, "ROOT", "どう"), (8, "？", "PUNCT", 7, "punct", "？")]
    assert W.asked("".join(t[5] for t in toks), toks, [x, y]) == [([x], True)]


def test_board_hold_and_call():
    x, y = "橋", "門"
    mk = lambda us: conv("b", "g", us, [x, y], x, "完了")                                       # noqa: E731
    two = [("佐藤", q([x, "は", "？"])), ("田中", q([y, "は", "？"])), ("鈴木", bare("直す", "完了"))]
    assert W.board_pick(mk(two), tie="新しい方") == (y, 2) and W.board_pick(mk(two), tie="保留")[0] == R.UNDECIDABLE
    called = two[:2] + [("鈴木", q(["佐藤", "さん"]) + bare("直す", "完了"))]                    # 最終発話で、古い問いを尋ねた人を呼ぶ
    b = W.board_run(mk(called), tie="保留")
    assert b["対象"] == x and b["絞り"] == "呼び掛け"
    to = [("佐藤", q(["鈴木", "さん", x, "は", "？"])), ("田中", q([y, "は", "？"])), ("鈴木", bare("直す", "完了"))]
    assert W.board_run(mk(to), tie="保留")["絞り"] == "宛先" and W.board_pick(mk(to), tie="保留")[0] == x
    row = mk(two)
    assert W.board_miss(row, W.board_run(row, tie="新しい方")) == "別の問いを選んだ" and W.board_miss(row, W.board_run(row, tie="保留")) == "過剰保留"
    noq = mk([("A", q([y, "は", "後", "。"])), ("A", q([x, "を", "頼む", "。"])), ("B", bare("直す", "完了"))])
    assert W.board_pick(noq, use_q=False, tie="保留")[0] == R.UNDECIDABLE and W.board_pick(noq, tie="保留")[0] == R.UNDECIDABLE


def test_touch_scores_and_mix():
    x, y = "橋", "門"
    us = [("佐藤", q([x, "を", "塗る", "の", "は", "？"])), ("田中", q([y, "の", "鍵", "は", "？"])),
          ("鈴木", [(1, "塗る", "VERB", 0, "ROOT", "塗り"), (2, "終える", "VERB", 1, "compound", "終え"), (3, "た", "AUX", 1, "aux", "た")])]
    us[0] = (us[0][0], [(i, w, "VERB" if w == "塗る" else p_, h, d, s_) for i, w, p_, h, d, s_ in us[0][1]])
    row = conv("t", "g", us, [x, y], x, "完了")
    sc = W.touch_scores(row)
    assert sc[x] == (0, 1) and sc[y] == (0, 0)                                                  # 「塗る」が、橋の問いの近くと最終発話に出る
    assert W.touch_pick(row, True)[0] == x and W.touch_pick(row, False)[0] == T.NO_CLUE
    assert W.pick_target(row, "板と手触り")[0] == x and W.pick_target(row, W.BOARD_HOLD)[0] == R.UNDECIDABLE


class FakeAttr:
    """作り物の語板: 語ごとに 3 次元の向き。"""
    V = {"橋": (1, 0, 0), "塗る": (1, 0.1, 0), "刷毛": (0.9, 0, 0.1), "門": (0, 1, 0), "鍵": (0, 1, 0.1), "回す": (0.1, 0.9, 0)}

    def of(self, w):
        import numpy as np
        v = self.V.get(w[0])
        return None if v is None else np.asarray(v, dtype=np.float32)


def test_attr_pick_and_measure():
    import i49zzzv_word_gate as G
    x, y = "橋", "門"

    def mk(i, group, last, gold):
        us = [("佐藤", q([x, "は", "？"])), ("田中", q([y, "は", "？"])), ("鈴木", [(1, last, "NOUN", 2, "obj", last), (2, "まだ", "ADV", 0, "ROOT", "まだ")])]
        r = conv(i, group, us, [x, y], gold, "進行中")
        return r
    rows = [mk("a1", "新", "刷毛", x), mk("a2", "新", "鍵", y), mk("a3", "不明", "机", None)]
    lines = {i: [(t[1], t[2]) for _, _, toks in r["発話"] for t in toks if t[2] in W.CONTENT] for i, r in enumerate(rows)}
    voc, swp = G.Vocab(lines, FakeAttr()), G.Vocab(lines, FakeAttr(), swap=True)
    assert W.attr_pick(rows[0], voc) == x and W.attr_pick(rows[1], voc) == y and W.attr_pick(rows[2], voc) == T.NO_CLUE
    res = W.measure_attr(rows, voc, swp)
    m = res["読み方ごと"]["板で残った問いを属性で選ぶ"]
    assert m["新"]["当たり"] == 2 and m["不明"]["保留"] == 1 and res["主の板からの動き"]["板で残った問いを属性で選ぶ"] == {"過剰保留 → 当たり": 2}
    assert res["手触りの診断"]["新"]["どちらにも無し"] == 2
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "刷毛"))
