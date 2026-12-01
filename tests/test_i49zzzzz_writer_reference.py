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
    assert c["発話の数"] == {2: 1, 3: 1} and c["印の無い発話"] == 0


def test_dump_has_no_text():
    import i49zzzzz_writer_reference_run as RUN
    tab = T.Table([(T.feats(t["言い方の語"]), t["状態"]) for t in train()])
    d = RUN.dump(world(), tab)
    assert d[1]["発話"][1]["名"] == "B" and d[1]["対象"] == "A" and d[3]["対象"] == "不"
    assert all(w not in json.dumps(d, ensure_ascii=False) for w in ("橋", "門", "直す"))
