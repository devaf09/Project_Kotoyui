"""小さな認知循環 v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_small_loop as L  # noqa: E402
import i49zzzzz_small_loop_run as R  # noqa: E402
import test_i49zzzzz_front_v09  # noqa: E402,F401（辿る時に問う語の並びを同じ表に足す）
import test_i49zzzzz_say_exp as T  # noqa: E402

Q, Q2, parse = T.Q, T.Q2, T.parse
T.S["丁「甲の話を読む」"], T.S["乙「丙は表に」"] = T.X.S["丁「甲の話を読む」"], T.X._put("乙", "丙", "表", "台")
DAY1 = [{"行": "甲「丙は表に」"}, {"行": "乙「丙は裏に」"}, {"行": "丁「甲の話を読む」"}, {"行": "丁「丙は表に」"}, {"問い": Q},
        {"行": "丁「見た」"}, {"問い": Q}]
DAY2 = [{"行": "甲「戊は表に」"}, {"行": "乙「戊は裏に」"}, {"問い": Q2}]


def _kinds(res):
    return [[(r["判断"]["種類"], r["判断"]["中身"]) for r in rows] for rows in res["日ごと"]]


def test_one_cycle_read_notice_ask_judge_keep_and_use_the_next_day():
    res = L.run([DAY1, DAY2], parse)
    first, second = res["日ごと"][0]
    assert first["入口の回答"] == L.F.S.HOLD and first["保留の理由"] == L.F.SPLIT_WHY and first["聞き返し"]["文"] == L.F.ASK_BACK   # 矛盾に気づき、聞き返す
    assert second["入口の回答"] == "表の台" and second["聞き返し"] is None                                               # 返事で判断する
    assert second["経験"] == [dict(出どころ="甲", 結果="支持", 物="丙", 日=1), dict(出どころ="乙", 結果="反証", 物="丙", 日=1)]   # 経験を残す
    nxt = res["日ごと"][1][0]
    assert nxt["入口の回答"] == L.F.S.HOLD and nxt["判断"]["種類"] == L.LEAN and nxt["判断"]["中身"] == "表の台"             # 翌日、入口は保留のまま、判断の欄だけ変わる
    assert nxt["判断"]["経験の出典"] == [dict(出どころ="甲", 結果="支持", 日=1, 物="丙")] and nxt["聞き返し"] is not None
    assert res["持ち越し"]["日"] == 2 and res["持ち越し"]["経験"]["未確認"] == [dict(物="戊", 刻み=nxt["経験の読み"] and 2, 候補={"表の台": ["甲"], "裏の台": ["乙"]})]


def test_without_the_reply_or_without_the_first_day_the_next_day_stays_a_plain_hold():
    assert _kinds(L.run([DAY1[:5] + [{"問い": Q}], DAY2], parse)) == [[(L.HOLD, None), (L.HOLD, None)], [(L.HOLD, None)]]
    assert _kinds(L.run([DAY2], parse)) == [[(L.HOLD, None)]]
    swapped = [{"行": "甲「戊は裏に」"}, {"行": "乙「戊は表に」"}, {"問い": Q2}]
    assert _kinds(L.run([DAY1, swapped], parse))[1] == [(L.LEAN, "裏の台")]                      # 場所でなく、言った人に付く


def test_a_wrong_lean_is_corrected_by_a_later_independent_report_and_the_experience_then_conflicts():
    day2 = DAY2 + [{"行": "己「戊は裏に」"}, {"問い": Q2}]
    day3 = [{"行": "甲「丙は裏に」"}, {"行": "乙「丙は表に」"}, {"問い": Q}]
    res = L.run([DAY1, day2, day3], parse)
    assert _kinds(res)[1] == [(L.LEAN, "表の台"), (L.ANSWER, "裏の台")]                         # 仮の答えは外れ、後の独立の報告で回答が出る
    assert [(e["出どころ"], e["結果"], e["日"]) for e in res["日ごと"][1][1]["経験"]][2:] == [("甲", "反証", 2), ("乙", "支持", 2)]
    last = res["日ごと"][2][0]
    assert last["判断"]["種類"] == L.HOLD and last["経験の読み"]["理由"] == "支持の多い出どころが無い"   # 1 勝 1 敗どうしでは傾かない


def test_runner_keeps_conditions_apart():
    out = R.observe({"条件": {"a": [DAY1, DAY2], "b": [DAY2]}}, L, parse)
    assert _kinds(out["a"])[1] == [(L.LEAN, "表の台")] and _kinds(out["b"]) == [[(L.HOLD, None)]]


def test_time_slot_is_recorded_only():
    """394 節: 時の欄を横に置いても、回答・判断・聞き返し・経験は同じ。欄は記録に載り、日ごとに作り直す。"""
    a, b = L.run([DAY1, DAY2], parse), L.run([DAY1, DAY2], parse, time=True)
    keys = ("入口の回答", "保留の理由", "判断", "聞き返し", "経験", "未確認")
    assert [[{k: r[k] for k in keys} for r in d] for d in a["日ごと"]] == [[{k: r[k] for k in keys} for r in d] for d in b["日ごと"]]
    assert all("時の欄" not in r for d in a["日ごと"] for r in d)
    first, second = b["日ごと"][0][0], b["日ごと"][1][0]
    assert len(first["時の欄"]["行ごと"]) == 4 and len(second["時の欄"]["行ごと"]) == 2
    assert first["時の欄"]["回答への使用"] == "未接続（記録だけ）"
