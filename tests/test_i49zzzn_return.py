"""I49zzzn 段 2: 戻った話題を場面の単位で見分ける（作り物の対話で確かめる）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import i49zzzn_return as R  # noqa: E402
import i49zzzn_return_run as T  # noqa: E402

A = ["旅行の宿をどこにするか決めよう", "宿は温泉の有る旅館が良いね", "旅館なら夕食も付くよ"]
B = ["予算の上限はいくらにする", "予算は一人二万円までで", "二万円だと交通費が厳しいかな"]
C = ["集合の時刻は朝八時でどう", "朝八時だと早すぎるかも", "じゃあ集合は九時にしよう"]
dlg = lambda order, texts: [(t, s) for t in order for s in texts[t]]
TX = {"a": A, "b": B, "c": C}
D1 = dlg("abca", TX) + [("b", "予算の話に戻ると二万円で足りるかな")]
D2 = dlg("cab", TX) + [("c", "集合の時刻は結局九時で良いね"), ("a", "旅館の温泉は楽しみだね")]


def test_scenes_and_questions():
    tags = [t for t, _ in D1]
    sc = R.scenes(tags)
    assert [s[0] for s in sc] == ["a", "b", "c", "a", "b"] and sc[0][1:] == (0, 3) and sc[-1][1:] == (12, 13)
    qs, _ = R.questions(tags)
    assert [(q["k"], q["good"]) for q in qs] == [(3, [0]), (4, [1])]


def test_readers_find_the_returned_scene_and_null_does_not():
    qs = R.prepare([D1, D2])
    assert len(qs) == 4 and qs[0]["n"] == 3 and qs[1]["n"] == 4
    m = R.measure(qs)
    assert m["問い"] == 4 and 0 < m["当てずっぽう"] < 0.5 and set(m["場所だけの比べ役"]) == set(R.BASES)
    by = {r["読み方"]: r for r in m["読み方ごと"]}
    assert len(by) == 6 and by["文字の数え・手掛かり 1 発話"]["一位が正解"] == 1.0 and by["文字の数え・珍しさ・手掛かり 場面の全部"]["一位が正解"] == 1.0
    assert by["文字の数え・手掛かり 1 発話"]["確かめの世界"] < 1.0 and by["文字の数え・手掛かり 1 発話"]["正解の順位の真ん中"] == 1.0
    assert by["文字の数え・手掛かり 1 発話"]["2 択・対 直前の場面"]["当たり"] == 1.0


def test_idf_ignores_own_dialogue_and_runner_hides_text():
    import json
    w = R.idf_of([R.K.grams(s) for s in A])
    assert w["旅館"] < w["?"] and "予算" not in w
    out = T.run([D1, D2], picks=2)
    assert len(out["例"]) == 2 and "旅館" not in json.dumps(out, ensure_ascii=False) and out["例"][0]["候補の数"] >= 3


def test_start_kind_and_boundary_separate_on_toy_dialogues():
    k = R.start_kind([D1, D2])
    assert k["場面の初め"] == 8 and k["戻り"] == 4 and k["新しい話題"] == 4 and len(k["読み方ごと"]) == 6
    r = k["読み方ごと"][0]
    assert r["戻りと新しい話題を分けられる割合"] == 1.0 and r["一番良い境での誤り"]["誤って新しいとした"] == 0 and r["一番良い境での誤り"]["誤って戻りとした・戻り先を取り違えた"] == 0
    assert r["確かめの世界"] < 1.0
    b = R.boundary([D1, D2], widths=(1,))
    assert b[0]["切れ目"] == 8 and b[0]["場面の途中"] == 14 and b[0]["切れ目と途中を分けられる割合"] > 0.7
    assert R._auc([2, 2], [1, 2]) == 0.75 and R._auc([], [1]) is None


def test_other_cues_on_toy_dialogues():
    nov = R.cue_novelty([D1, D2], widths=(1,))
    assert nov["切れ目"][0]["切れ目"] == 8 and nov["切れ目"][0]["途中"] == 14 and nov["新しい話題"][0]["新しい話題"] == 4 and nov["新しい話題"][0]["戻り"] == 4
    assert nov["新しい話題"][0]["分けられる割合"] > 0.9                     # 初めての話題の発話は、出ていない組が多い
    ed = R.cue_edges([D1, D2])
    assert set(ed) == {"頭の 2 文字", "終わりの 2 文字", "両方"} and ed["両方"]["切れ目"] == 8 and 0 <= ed["頭の 2 文字"]["分けられる割合"] <= 1
    sp = [["甲" if (i // 3) % 2 == 0 else "乙" for i in range(len(D1))], ["甲"] * len(D2)]
    c = R.cue_speaker([D1, D2], sp)
    assert c["切れ目"] == 8 and c["途中"] == 14 and c["切れ目で話し手が替わる割合"] == 0.5 and c["途中で話し手が替わる割合"] == 0.0 and c["分けられる割合"] == 0.75
