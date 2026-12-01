"""I49zzzs 段 3: 作業の鍵を本文から推定する（作り物の話で確かめる）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import i49m_attr_base as AB  # noqa: E402
import i49zzzs_infer_key as K  # noqa: E402
import i49zzzs_infer_key_run as R  # noqa: E402

T = lambda *ws: [(w, "NOUN", False) for w in ws]
row = lambda task, state, text, *ws: {"作業": task, "状態": state, "文": text, "語": T(*ws)}
EASY = [row("値札", "進行中", "値札を貼っている途中だよ", "値札", "貼る"), row("掃除", "未着手", "床の掃除はまだ手を付けていない", "床", "掃除"),
        row("値札", "中断", "値札を貼るのは一度止めた", "値札", "貼る", "止める"), row("掃除", "完了", "床の掃除は済ませた", "床", "掃除", "済ませる"),
        row("棚", "未着手", "奥の棚は後で直す", "棚", "直す")]
HARD = [row("値札", "進行中", "値札を貼っている途中だよ", "値札"), row("掃除", "未着手", "床はまだ手を付けていない", "床"),
        row("値札", "中断", "あのシールの件は止めた", "シール"), row("掃除", "完了", "モップ掛けは済んだ", "モップ")]
BOARD = [dict(name=n, pos="名詞", attrs={"種類": a}) for n, a in (("値札", {"札": 1.0}), ("シール", {"札": 0.9, "貼る物": 0.3}), ("床", {"掃除": 1.0}), ("モップ", {"掃除": 0.9, "道具": 0.3}))]


def test_easy_story_is_fully_recognised():
    for kind in ("文字の波", "文字の数え", "見出し語"):
        m = K.measure([EASY], kind)
        assert m["再言及の行"] == 2 and m["初めての行"] == 2 and m["再言及の見分け"] == 1.0 and m["状態を読む"] == 1.0, kind
        assert m["分かれ具合"] == 1.0 and m["初めてか再びか"] == 1.0 and m["一番良い境での誤り"]["誤って 1 つにまとめた"] == 0 and m["一番良い境での誤り"]["誤って分けた"] == 0
    assert K.measure([EASY], "文字の波")["結んで足す"] == 1.0
    assert K.measure([EASY], "文字の数え")["直前の行の状態"] == 0.0 and 0 < K.measure([EASY], "見出し語")["当てずっぽう"] < 1


def test_paraphrase_needs_attributes():
    lem = K.measure([HARD], "見出し語")
    att = K.measure([HARD], "属性", attr_of=AB.AttrBase(BOARD).of)
    assert lem["分かれ具合"] == 0.5 and att["分かれ具合"] == 1.0 and att["再言及の見分け"] == 1.0 and att["状態を読む"] == 1.0
    assert lem["一番良い境での誤り"]["誤って 1 つにまとめた"] + lem["一番良い境での誤り"]["誤って分けた"] >= 1


def test_best_cut_counts_merge_and_split():
    recs = [dict(best=0.9, hit=True, re=True), dict(best=0.8, hit=False, re=False), dict(best=0.2, hit=False, re=True), dict(best=0.1, hit=False, re=False)]
    c = K.best_cut(recs)
    assert c["誤って 1 つにまとめた"] + c["誤って分けた"] == 1 and c["行"] == 4      # 境を .85 に置けば、誤りは「.2 の再言及を分けた」1 つ


def test_runner_reads_tables_and_hides_text(tmp_path):
    import json
    import i49zzzj_scene as S
    qs = [dict(問="q1", 条件="-", 履歴=[dict({r: S.NONE for r in S.ROLES}, 文=r["文"], 切れ目=False) for r in EASY], 候補={}, 正解="A")]
    aux = {("q1", "履歴", i): {"作業ID": r["作業"], "作業の状態": r["状態"]} for i, r in enumerate(EASY, 1)}
    stories, ids = R.stories_of(qs, aux)
    assert len(stories) == 1 and ids[0] == ("q1", [1, 2, 3, 4, 5])
    res = R.run(stories, ids, ["文字の波", "文字の数え"], picks=2)
    assert res["行の数"] == 5 and len(res["例"]) == 2 and res["例"][0]["問"] == "q1" and "値札" not in json.dumps(res, ensure_ascii=False)


def test_return_distance_buckets_and_history_only_table(tmp_path):
    m = K.measure([EASY], "文字の数え")
    g = m["戻りの距離ごと"]
    assert [g[k]["行"] for k in g] == [0, 2, 0] and g["2〜3 行前"]["当たり"] == 2          # 値札 → 掃除 → 値札 → 掃除: どちらも 2 行前に戻る
    p = tmp_path / "long.tsv"
    p.write_text("問\t条件\t役\t行\t文\n" + "".join(f"L1\t-\t履歴\t{i}\t{r['文']}\n" for i, r in enumerate(EASY, 1)), encoding="utf-8")
    qs = R.read_history(str(p))
    assert len(qs) == 1 and len(qs[0]["履歴"]) == 5 and qs[0]["履歴"][0]["文"] == EASY[0]["文"]
    aux = {("L1", "履歴", i): {"作業ID": r["作業"], "作業の状態": r["状態"]} for i, r in enumerate(EASY, 1)}
    stories, ids = R.stories_of(qs, aux)
    assert len(stories[0]) == 5 and R.run(stories, ids, ["文字の数え"], picks=2)["鍵ごと"][0]["再言及の見分け"] == 1.0
