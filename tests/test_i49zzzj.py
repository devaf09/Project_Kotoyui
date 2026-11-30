"""I49zzzj（場面を保つ表現の比べ）の部品の確かめ。作り物の表だけを使う。"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402

PEOPLE = ("母", "父", "姉", "弟")
PLACES = ("台所", "庭", "駅", "教室", "店", "公園", "車", "浜")
GOALS = ("料理", "水やり", "見送り", "勉強", "買い物", "散歩", "移動", "釣り")
THINGS = ("鍋", "じょうろ", "切符", "ノート", "かご", "ボール", "地図", "竿", "皿", "ほうき", "傘", "本")


def line(p, pl, th, g, cut=False):
    return {"人物": p, "場所": pl, "物": th, "目標": g, "切れ目": cut}


def scene_world(n=32, flip=False):
    """場面 = 場所と目標。人は交代し、物は毎行替わる。違う方の候補は、直前の人と物を持って別の場所・目標へ行く。"""
    qs = []
    for i in range(n):
        s, o = i % 8, (i + 3) % 8
        a, b = PEOPLE[i % 4], PEOPLE[(i + 1) % 4]
        H = [line(a if t % 2 == 0 else b, PLACES[s], THINGS[(i + t) % 12], GOALS[s]) for t in range(5)]
        H = [line(PEOPLE[(i + 2) % 4], PLACES[o], THINGS[(i + 7) % 12], GOALS[o])] + [dict(H[0], 切れ目=True)] + H[1:]
        good = line(PEOPLE[(i + 3) % 4], PLACES[s], THINGS[(i + 9) % 12], GOALS[s])
        bad = line(H[-1]["人物"], PLACES[o], H[-1]["物"], GOALS[o])
        ans = "A" if i % 2 == 0 else "B"
        cand = {ans: good, ("B" if ans == "A" else "A"): bad}
        if flip and (i // 2) % 2 == 1:                      # 決まりの無い表: 半分の問いで正解を入れ替える
            ans = "B" if ans == "A" else "A"
        qs.append(dict(問=str(i + 1), 条件=("場所が替わる", "目標が替わる")[i % 2], 履歴=H, 候補=cand, 正解=ans))
    return qs


def pair_world(n=32):
    """場所も物も、履歴に同じ回数・同じ重みで出る。違うのは組み合わせだけ。"""
    qs = []
    for i in range(n):
        p1, p2 = PLACES[i % 8], PLACES[(i + 1) % 8]
        t1, t2 = THINGS[i % 12], THINGS[(i + 5) % 12]
        H = [line(PEOPLE[0], p1, t1, NONE_), line(PEOPLE[1], p2, t2, NONE_)] * 3
        seen, unseen = line("-", p1, t1, "-"), line("-", p1, t2, "-")
        if i % 4 >= 2:
            seen, unseen = line("-", p2, t2, "-"), line("-", p2, t1, "-")
        ans = "A" if i % 2 == 0 else "B"
        qs.append(dict(問=str(i + 1), 条件="組み合わせ", 履歴=H, 候補={ans: seen, ("B" if ans == "A" else "A"): unseen}, 正解=ans))
    return qs


NONE_ = S.NONE


def test_weights_halve_every_half_lines():
    w = S.weights(9, half=4)
    assert abs(w[-1] - 1.0) < 1e-9 and abs(w[-5] - 0.5) < 1e-9 and abs(w[0] - 0.25) < 1e-9


def test_share_skips_unknown():
    H = [line("母", "台所", "-", "料理"), line("父", "-", "鍋", "料理")]
    assert S.share(H, "場所", "台所") == 1.0               # 分からない行は数えない
    assert S.share(H, "物", "皿") == 0.0
    assert S.share([line("母", "-", "-", "-")], "場所", "台所") is None
    assert S.share(H, ("人物", "目標"), ("父", "料理")) == pytest.approx(1 / (1 + 0.5 ** 0.25))


def test_roundtrip(tmp_path):
    qs = scene_world(8)
    p = tmp_path / "items.tsv"
    S.write_items(p, qs)
    back = S.read_items(p)
    drop = lambda ln: {k: v for k, v in ln.items() if k != "文"}   # 読んだ行には「文」が付く（空）
    assert len(back) == 8 and back[0]["正解"] == qs[0]["正解"] and [drop(x) for x in back[3]["履歴"]] == [drop(x) for x in qs[3]["履歴"]]
    assert drop(back[0]["候補"]["A"]) == {k: v for k, v in qs[0]["候補"]["A"].items() if k not in ("切れ目", "文")}


def test_read_rejects_incomplete(tmp_path):
    p = tmp_path / "bad.tsv"
    p.write_text("\t".join(S.COLS) + "\n1\tx\t履歴\t1\t母\t台所\t鍋\t料理\t0\t-\t\n", encoding="utf-8")
    with pytest.raises(ValueError):
        S.read_items(p)


def test_scene_world_roles_win_where_person_and_last_line_fail():
    r = S.measure(scene_world())["読み方"]
    assert r["役割別の数え"]["当たり"] == 1.0
    assert r["前の行だけ"]["当たり"] == 0.5 and r["前の行だけ"]["同点"] == 32   # 直前の行とは、どちらの候補も 2 席ずつ合う
    assert r["人物だけ"]["当たり"] < 0.5
    assert r["場所を除く"]["当たり"] >= r["人物だけ"]["当たり"]
    assert r["役割別の数え"]["切れ目の見分け"] > 0.9         # 場面が替わった行は、合わなさが大きい


def test_pair_world_only_pairs_can_tell():
    r = S.measure(pair_world())["読み方"]
    assert r["役割別の数え"]["当たり"] == 0.5               # 席ごとの数えは、新しい方の行の物に引かれるだけ（半分は逆）
    assert r["組の数え"]["当たり"] == 1.0
    assert r["役割別と組"]["当たり"] == 1.0


def test_null_table_is_chance():
    m = S.measure(scene_world(flip=True))
    for n in S.NAMES:
        assert m["読み方"][n]["当たり"] == 0.5, n
    assert m["揺れ"] == pytest.approx(0.0884, abs=1e-4)


def test_unknown_roles_are_aligned_between_candidates():
    H = [line("母", "台所", "鍋", "料理")] * 3
    q = dict(問="1", 条件="x", 履歴=H, 候補={"A": line("母", "-", "-", "-"), "B": line("父", "台所", "鍋", "料理")}, 正解="A")
    r = S.measure([q])["読み方"]
    assert r["役割別の数え"]["当たり"] == 1.0               # 比べるのは、両方で分かっている人物の席だけ


def test_swapping_candidates_keeps_hits():
    qs = scene_world()
    sw = [dict(q, 候補={"A": q["候補"]["B"], "B": q["候補"]["A"]}, 正解="B" if q["正解"] == "A" else "A") for q in qs]
    a, b = S.measure(qs)["読み方"], S.measure(sw)["読み方"]
    for n in S.NAMES:
        assert a[n]["当たり"] == b[n]["当たり"] and a[n]["同点"] == b[n]["同点"], n


def test_pair_control_with_equal_weights():
    """薄めない（どの行も同じ重み）と、席ごとの数えは全部同点になり、組の数えだけが分けられる。"""
    r = S.measure(pair_world(), half=float("inf"))["読み方"]
    assert r["役割別の数え"]["同点"] == 32 and r["役割別の数え"]["当たり"] == 0.5
    assert r["組の数え"]["当たり"] == 1.0 and r["組の数え"]["同点"] == 0


def test_probe_line_counts_and_first_line_never_scored():
    m = S.measure(scene_world(), probe=2)["読み方"]["役割別の数え"]
    assert m["検査の行の切れ目"] == 32 and m["検査の行の続き"] == 0      # 作り物では 2 行目が必ず切れ目
    assert m["切れ目の行"] == 32 and m["続きの行"] == 32 * 4               # 1 行目は数えない（6 行の履歴で 5 行）
    assert m["検査の行の見分け"] is None                                  # 片方しか無い時は数を出さない


def change_world(n=32):
    """場面が 3 行目で替わり、4 行目はその席が分からない。続きは新しい場面。古い方が履歴に多い。"""
    qs = []
    for i in range(n):
        a, b = PLACES[i % 8], PLACES[(i + 3) % 8]
        H = [line("母", a, "鍋", "料理"), line("母", a, "鍋", "料理"), line("母", b, "鍋", "料理", cut=True), line("母", "-", "鍋", "料理")]
        ans = "A" if i % 2 == 0 else "B"
        qs.append(dict(問=str(i + 1), 条件="場所が替わる", 履歴=H, 正解=ans,
                       候補={ans: line("母", b, "鍋", "料理"), ("B" if ans == "A" else "A"): line("母", a, "鍋", "料理")}))
    return qs


def test_change_world_newest_value_follows_and_long_counts_do_not():
    r4 = S.measure(change_world(), half=4)["読み方"]
    assert r4["席ごとの最新の値"]["当たり"] == 1.0
    assert r4["役割別の数え"]["当たり"] == 0.0              # 長く持つと、古い場面の方が多い
    assert r4["前の行だけ"]["同点"] == 32                   # 直前の行は、その席が分からない
    assert S.measure(change_world(), half=0.5)["読み方"]["役割別の数え"]["当たり"] == 1.0   # 短く持てば追える


# ---- JMultiWOZ の状態から表を作る道具（作り物の対話で確かめる） ----
def _dlg(seq):
    """(分野, 物) の並び → 対話。USER と SYSTEM を交互に置く。"""
    turns = []
    for k, (dom, ent) in enumerate(seq):
        turns.append(dict(turn_id=2 * k, speaker="USER", utterance="x"))
        turns.append(dict(turn_id=2 * k + 1, speaker="SYSTEM", utterance="y", dialogue_state=dict(
            belief_state=dict(general=dict(active_domain=dom, city="町")),
            db_result=dict(active_entity=None if ent is None else dict(name=ent)))))
    return dict(turns=turns)


def test_jmwoz_lines_and_build():
    import importlib
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    J = importlib.import_module("i49zzzj_jmwoz_items")
    d1 = _dlg([("宿", None), ("宿", "宿1"), ("宿", "宿1"), ("店", "店1"), ("店", "店1"), ("宿", "宿1")])
    d2 = _dlg([("車", None), ("車", "車1"), ("車", "車1")])
    L1, L2 = J.lines(d1), J.lines(d2)
    assert [ln["切れ目"] for ln in L1] == [False, False, False, True, False, True]
    assert L1[0]["物"] == "-" and L1[1]["物"] == "宿1" and L1[0]["人物"] == "-"
    qs, st = J.build(["a", "b"], [L1, L2])
    assert st["行"] == 9 and st["切れ目の行"] == 2 and st["戻る行"] == 1 and st["初めての分野に替わる行"] == 1
    assert st["場面の数"] == 4 and st["場面の長さ"]["最大"] == 3
    conds = [q["条件"] for q in qs]
    assert conds.count("戻る・他の対話") == 1 and conds.count("続く・前の場面") == 1
    for q in qs:                                             # 正解の候補は、その行の本物の値
        name, t, _ = q["問"].split(":")
        src = dict(a=L1, b=L2)[name][int(t) - 1]
        assert q["候補"][q["正解"]] == {r: src[r] for r in S.ROLES}
        assert len(q["履歴"]) == int(t) - 1
    assert {q["正解"] for q in qs} == {"A", "B"}


def test_jmwoz_table_roundtrip(tmp_path):
    import importlib
    J = importlib.import_module("i49zzzj_jmwoz_items")
    d1 = _dlg([("宿", "宿1"), ("宿", "宿1"), ("宿", "宿1"), ("店", "店1"), ("店", "店1"), ("宿", "宿1")])
    d2 = _dlg([("車", "車1"), ("車", "車1"), ("車", "車1")])
    qs, _ = J.build(["a", "b"], [J.lines(d1), J.lines(d2)])
    p = str(tmp_path / "t.tsv")
    S.write_items(p, qs)
    r = S.measure(S.read_items(p), half=float("inf"))
    assert r["読み方"]["役割別の数え"]["条件ごと"]["戻る・他の対話"] == 1.0   # 戻る問いは、数えなら当たる
    assert r["読み方"]["前の行だけ"]["条件ごと"]["戻る・他の対話"] == 0.5     # 前の行だけでは同点


def test_object_under_goal():
    """目標が替わった直後、物がまだ出ていない時: 最新の値は前の場面の物に引かれて同点、目標の下に物は当たる。"""
    L = lambda g, o: {"人物": "-", "場所": "町", "物": o, "目標": g}
    hist = [L("宿", "宿1"), L("宿", "宿1"), L("店", "-")]
    good, bad = L("店", "店1"), L("宿", "宿1")
    roles = list(S.ROLES)
    a, b = S.scores(hist, good, roles), S.scores(hist, bad, roles)
    assert a["席ごとの最新の値"] == b["席ごとの最新の値"]
    assert a["目標の下に物"] > b["目標の下に物"]
    hist2 = hist + [L("店", "店1")]                          # 物が出た後は、最新の値と同じ
    a2 = S.scores(hist2, good, roles)
    assert a2["目標の下に物"] == a2["席ごとの最新の値"] == 1.0


def test_bundle_by_cue():
    """寄り道から戻る: 最後の行が場所だけ。束を引く形は、その場所の前の束（人物・物・目標）を呼び戻す。"""
    L = lambda p, pl, o, g: {"人物": p, "場所": pl, "物": o, "目標": g}
    hist = [L("甲", "室1", "物1", "目1"), L("甲", "室1", "物1", "目1"), L("乙", "室2", "物2", "目2"), L("乙", "室2", "物2", "目2"), L("-", "室1", "-", "-")]
    good, bad = L("甲", "室1", "物1", "目1"), L("乙", "室2", "物2", "目2")
    roles = list(S.ROLES)
    a, b = S.scores(hist, good, roles), S.scores(hist, bad, roles)
    assert a["手掛かりで束を引く"] == 1.0 and b["手掛かりで束を引く"] == 0.0
    assert a["席ごとの最新の値"] < b["席ごとの最新の値"]          # 最新の値は、寄り道の側に引かれる
    hist2 = [L("甲", "室1", "物1", "目1"), L("甲", "室1", "-", "目2")]   # 合う行が無い席は使わない（前の物を残さない）
    c = S.scores(hist2, L("甲", "室1", "物9", "目2"), roles)
    assert c["手掛かりで束を引く"] == 1.0


def test_aux_and_pair_score(tmp_path):
    p = tmp_path / "aux.tsv"
    p.write_text("問\t役\t行\t対ID\t現在地\n1\t履歴\t1\tP1\t室\n2\t履歴\t1\tP1\t庭\n3\t履歴\t1\tP2\t室\n4\t履歴\t1\tP2\t庭\n5\t履歴\t1\t-\t室\n", encoding="utf-8")
    aux = S.read_aux(str(p))
    assert aux[("1", "履歴", 1)]["現在地"] == "室"
    pairs = S.pairs_of(aux)
    assert pairs == {"P1": ["1", "2"], "P2": ["3", "4"]}
    r = S.pair_score({"読み": {"1": 1.0, "2": 1.0, "3": 1.0, "4": 0.5, "5": 1.0}}, pairs)["読み"]
    assert r["対の数"] == 2 and r["両方当たり"] == 1 and r["片方だけ"] == 1 and r["両方当たりの割合"] == 0.5


def test_measure_detail():
    qs = scene_world(6)
    d = {}
    S.measure(qs, detail=d)
    assert set(d) == set(S.NAMES) and len(d["前の行だけ"]) == 6
