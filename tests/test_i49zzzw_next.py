"""I49zzzw: 「先を予測する」二択の対（作り物の話し合いで確かめる）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import i49zzzw_next as N  # noqa: E402

WORDS = {"海": "海の波と砂浜と貝がら", "山": "山の頂と峠と尾根みち", "町": "町の市場と広場と路地", "森": "森の木立と苔と小鳥たち"}


def talk(order, n=6):
    """話題ごとに n 発話。発話は、その話題の語と番号。話し手は A・B の交代。"""
    dlg = [(t, f"{WORDS[t]}の話その{i}") for t in order for i in range(n)]
    return dlg, ["AB"[i % 2] for i in range(len(dlg))]


def test_points_split_by_kind_and_drop_mixed_future():
    tags = ["海"] * 4 + ["山"] * 4
    pts, mixed = N.points(tags, 2, 2, 0)
    assert pts["同じ話題の続き"] == [2, 6] and pts["切れ目のすぐ後"] == [5] and pts["別の話題へ"] == [4] and mixed == 1      # t=3 は未来が 海・山 に跨る
    pts, mixed = N.points(["海", "海", "山", "海", "海", "海"], 2, 1, 1)
    assert 2 not in pts["同じ話題の続き"] + pts["切れ目のすぐ後"] and mixed >= 1                                       # 間に別の話題を挟む時点は入れない


def test_pairs_do_not_overlap_and_match_candidate_speaker():
    dlg, sp = talk(["海", "山", "町", "森", "海", "山"])
    tags = [t for t, _ in dlg]
    prs, stat = N.build([dlg], [sp], 3, 1, 0)
    for k in N.KINDS:
        last = -1
        for p in prs[k]:
            assert p["t1"] - 3 > last - 1 and p["t1"] + 1 <= p["t2"] - 3                    # 対どうしも、4 つの区間も重ならない
            assert tags[p["t1"]] != tags[p["t2"]] and sp[p["t1"]] == sp[p["t2"]]
            last = p["t2"] + 1
    assert len(prs["同じ話題の続き"]) >= 2 and len(prs["別の話題へ"]) >= 1 and stat["種類ごと"]["別の話題へ"]["時点"] == 5


def test_continuation_is_easy_and_null_world_is_chance():
    D = [talk(o, 8) for o in (["海", "山", "町", "森", "海", "町"], ["森", "町", "山", "海", "森", "山"], ["町", "海", "森", "山", "町", "海"])]
    res = N.measure([d for d, _ in D], [s for _, s in D], grid=((3, 1, 0),))
    c = res[0]["種類ごと"]["同じ話題の続き"]
    for r in N.READS:
        m = c["読み方"][r]
        assert m["問いごとの当たり"] == 1.0 and m["対の両方当たり"] == 1.0 and m["片方だけ"] == 0.0      # 話題ごとに語が違う作り物なら、続きは全部当たる
        assert m["確かめの世界"] < 1.0
    assert c["対"] >= 6 and c["使えた対話"] == 3
    s = res[0]["種類ごと"]["別の話題へ"]["読み方"]["文字の数え"]
    assert s["問いごとの当たり"] <= 0.75                                                         # 別の話題へ移る先は、履歴の文字からは選べない


def test_runner_output_has_no_text():
    import json
    import i49zzzw_next_run as RUN
    D = [talk(o, 8) for o in (["海", "山", "町", "森", "海", "町"], ["森", "町", "山", "海", "森", "山"])]
    res = RUN.run([d for d, _ in D], [s for _, s in D], picks=2)
    txt = json.dumps(res, ensure_ascii=False)
    assert len(res["条件"]) == len(N.GRID) and res["例"] and all(w not in txt for w in ("砂浜", "尾根", "市場", "木立"))
    assert all(set(e) == {"種類", "対話", "早い側の時点", "遅い側の時点", "早い側の問い", "遅い側の問い"} for e in res["例"])
