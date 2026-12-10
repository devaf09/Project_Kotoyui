"""修飾を残す比較（掲示板 #723、開発用）の確かめ（手で書いた語の並び、架空）。既定では何も変わらない事。
名に掛かる述語が違えば別々に残る事。印の無い名が 1 つの鍵にまとまって前の場所を更新できる事。名だけの問いは割れて保留に成る事。"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_small_loop as L  # noqa: E402
import test_i49zzzzz_small_loop as T  # noqa: E402

F, W = L.F, L.F.SW.W
S = T.T.S


def _line(verb, place, item="丙"):
    """「（verb）た item を place に 置く」。verb が None なら修飾なし。話者なし。"""
    toks, pos = [], 1
    if verb:
        toks += [(1, verb, "VERB", 3, "acl", verb), (2, "た", "AUX", 1, "aux", "た")]
        pos = 3
    v = pos + 4
    toks += [(pos, item, "NOUN", v, "obj", item), (pos + 1, "を", "ADP", pos, "case", "を"),
             (pos + 2, place, "NOUN", v, "obl", place), (pos + 3, "に", "ADP", pos + 2, "case", "に"), (v, "置く", "VERB", v, "ROOT", "置く")]
    return toks


def _ask(verb, item="丙"):
    toks, pos = [], 1
    if verb:
        toks += [(1, verb, "VERB", 3, "acl", verb), (2, "た", "AUX", 1, "aux", "た")]
        pos = 3
    v = pos + 3
    toks += [(pos, item, "NOUN", v, "nsubj", item), (pos + 1, "は", "ADP", pos, "case", "は"),
             (pos + 2, "どこ", "PRON", v, "obl", "どこ"), (v, "ある", "VERB", v, "ROOT", "ある"), (v + 1, "？", "PUNCT", v, "punct", "？")]
    return toks


S["拾った丙を表に"], S["買った丙を裏に"] = _line("拾う", "表"), _line("買う", "裏")
S["丙を庭に"] = _line(None, "庭")
S["拾った丙はどこ？"], S["買った丙はどこ？"], S["丙はどこ？"] = _ask("拾う"), _ask("買う"), _ask(None)
for _w in ("表", "裏", "庭"):                                   # 辿る時に問う語の並び（回答の場所を物として問い直す）
    S["拾った" + _w + "はどこ？"], S["買った" + _w + "はどこ？"], S[_w + "はどこ？"] = _ask("拾う", _w), _ask("買う", _w), _ask(None, _w)


def _run(lines, q, mark):
    t = F.open_talk(version=F.VERSION9, mark=mark)
    for s in lines:
        t = F.hear(t, s, T.parse)
    return t, F.ask(t, q, T.parse)


def test_default_is_unchanged_and_the_two_things_collapse():
    two = ["拾った丙を表に", "買った丙を裏に"]
    for q in ("拾った丙はどこ？", "買った丙はどこ？"):
        t, a = _run(two, q, False)
        assert "修飾" not in t["波"] and a["回答"] == "裏"                      # 現行: どちらの問いにも後の行の場所
    t, a = _run(two[::-1], "買った丙はどこ？", False)
    assert a["回答"] == "表"
    plain = json.dumps(L.run([T.DAY1, T.DAY2], T.parse), ensure_ascii=False, sort_keys=True, default=str)
    assert plain == json.dumps(L.run([T.DAY1, T.DAY2], T.parse, mark=False), ensure_ascii=False, sort_keys=True, default=str)


def test_marked_keys_keep_the_two_things_apart_in_both_orders():
    for two in (["拾った丙を表に", "買った丙を裏に"], ["買った丙を裏に", "拾った丙を表に"]):
        t, a = _run(two, "拾った丙はどこ？", True)
        assert a["回答"] == "表" and sorted({n["句"] for k in t["波"]["保存"]["行"] for n in k["ほかの名詞"]}) == ["丙〔拾う〕", "丙〔買う〕"]
        assert not any(e.get("取り下げ") for es in t["波"]["鍵"].values() for e in es)
        assert _run(two, "買った丙はどこ？", True)[1]["回答"] == "裏"


def test_a_bare_name_joins_the_only_fitting_key_and_updates_its_place():
    t, a = _run(["拾った丙を表に", "丙を庭に"], "拾った丙はどこ？", True)
    assert a["回答"] == "庭" and [e.get("取り下げ") for e in t["波"]["鍵"][("丙〔拾う〕", "表")]] == ["2"]
    t, a = _run(["拾った丙を表に", "買った丙を裏に", "丙を庭に"], "拾った丙はどこ？", True)   # 合う鍵が 2 つ: まとめない
    assert ("丙", "庭") in t["波"]["鍵"] and a["回答"] == F.S.HOLD


def test_a_bare_question_after_two_things_is_a_split_hold():
    t, a = _run(["拾った丙を表に", "買った丙を裏に"], "丙はどこ？", True)
    assert a["回答"] == F.S.HOLD and a["保留の理由"] == F.SPLIT_WHY and len(a["思考の波"]["候補"]) == 2
    assert F.ask_back(t, a)[1] is not None


def test_fits():
    assert W.fits("丙", "丙〔拾う〕") and W.fits("丙〔拾う〕", "丙〔拾う〕") and not W.fits("丙〔拾う〕", "丙〔買う〕") and not W.fits("丙", "丁")
    assert W.split_key("丙〔拾う〕") == ("丙", "拾う") and W.split_key("丙") == ("丙", "")


def test_refer_copy_only_adds_a_column_and_a_mark():
    import i49zzzzz_probe as P
    plain = L.run([T.DAY1, T.DAY2], T.parse)
    with P.watch() as marks:
        seen = L.run([T.DAY1, T.DAY2], T.parse, refer=True)
    cut = dict(seen, 日ごと=[[{k: v for k, v in r.items() if k != "指示の語"} for r in rows] for rows in seen["日ごと"]])
    assert json.dumps(plain, ensure_ascii=False, sort_keys=True, default=str) == json.dumps(cut, ensure_ascii=False, sort_keys=True, default=str)
    assert all("指示の語" in r and r["指示の語"]["回答への使用"].startswith("未接続") for rows in seen["日ごと"] for r in rows)
    n = sum(len(rows) for rows in seen["日ごと"])
    assert len(P.at(marks, L.PT_REFER)) == n and all("指示の語" not in r for rows in plain["日ごと"] for r in rows)


def _did(verb, lead, item="丙"):
    """「（lead）item を verb」。lead = ("その", "DET", "det") など。場所なし。話者なし。"""
    toks = [(1, lead[0], lead[1], 2, lead[2], lead[0])] if lead else []
    pos = len(toks) + 1
    toks = [(t[0], t[1], t[2], pos, t[4], t[5]) for t in toks]
    return toks + [(pos, item, "NOUN", pos + 2, "obj", item), (pos + 1, "を", "ADP", pos, "case", "を"), (pos + 2, verb, "VERB", pos + 2, "ROOT", verb)]


S["その丙を洗う"], S["別の丙を洗う"] = _did("洗う", ("その", "DET", "det")), _did("洗う", ("別", "ADJ", "nmod"))
S["洗った丙を裏に"] = _line("洗う", "裏")


def _ways(lines):
    import i49zzzzz_event_note as N
    notes = [N.note(i + 1, s, T.parse) for i, s in enumerate(lines)]
    return N, N.paths(notes, lines, T.parse)


def test_event_note_restores_the_path_only_when_the_text_gives_each_step():
    N, a = _ways(["拾った丙を表に", "その丙を洗う", "洗った丙を裏に"])
    full = [w for w in a if w["言及"]["行"] == 3][0]
    assert full["段1"] == N.FIXED and full["段1の候補"][0]["行"] == 2 and full["段2"] == N.FIXED
    assert full["終わり"]["行"] == 1 and len(full["終わり"]["修飾の動詞の位置"]) == 1                 # 3 行目 → 2 行目 → 1 行目の修飾つきの言及
    N, b = _ways(["拾った丙を表に", "別の丙を洗う", "洗った丙を裏に"])
    half = [w for w in b if w["言及"]["行"] == 3][0]
    assert half["段1"] == N.FIXED and half["段2"] == N.UNKNOWN and half["段2の理由"].startswith(N.NO_REFER) and half["終わり"] is None
    N, c = _ways(["拾った丙を表に", "洗った丙を裏に"])                                              # 中間の行を抜くと成り立たない
    cut = [w for w in c if w["言及"]["行"] == 2][0]
    assert cut["段1"] == N.UNKNOWN and cut["段1の理由"] == N.NO_EVENT and cut["段2"] is None
    N, d = _ways(["その丙を洗う", "別の丙を洗う", "洗った丙を裏に"])                                # された事が 2 つ: 選ばない
    assert [w for w in d if w["言及"]["行"] == 3][0]["段1の理由"] == N.MANY


def test_event_note_only_adds_a_column_and_a_mark():
    import i49zzzzz_probe as P
    plain = L.run([T.DAY1, T.DAY2], T.parse)
    with P.watch() as marks:
        seen = L.run([T.DAY1, T.DAY2], T.parse, note=True)
    cut = dict(seen, 日ごと=[[{k: v for k, v in r.items() if k != "控え"} for r in rows] for rows in seen["日ごと"]])
    assert json.dumps(plain, ensure_ascii=False, sort_keys=True, default=str) == json.dumps(cut, ensure_ascii=False, sort_keys=True, default=str)
    assert len(P.at(marks, L.PT_NOTE)) == sum(len(rows) for rows in seen["日ごと"])
    assert all(r["控え"]["回答への使用"].startswith("未接続") for rows in seen["日ごと"] for r in rows)


for _w in ("表", "裏", "庭"):
    S["洗った" + _w + "はどこ？"] = _ask("洗う", _w)
S["洗った丙はどこ？"] = _ask("洗う")


def _day(lines, q, **kw):
    return L.run([[{"行": s} for s in lines] + [{"問い": q}]], T.parse, **kw)["日ごと"][0][0]


def test_link_uses_a_finished_path_only_at_read_time():
    a = ["拾った丙を表に", "その丙を洗う", "洗った丙を裏に"]
    base = _day(a, "拾った丙はどこ？", mark=True, note=True)
    used = _day(a, "拾った丙はどこ？", mark=True, note=True, link=True)
    assert base["入口の回答"] == "表" and used["入口の回答"] == "裏" and [g["行"] for g in used["根拠"]] == [3]     # つないで初めて、後の行から答える
    b = ["拾った丙を表に", "別の丙を洗う", "洗った丙を裏に"]
    assert _day(b, "拾った丙はどこ？", mark=True, note=True, link=True)["入口の回答"] == "表"                  # 経路が途中で不明: 上書きしない
    c = ["拾った丙を表に", "洗った丙を裏に"]
    assert _day(c, "拾った丙はどこ？", mark=True, note=True, link=True)["入口の回答"] == "表"                  # 中間の行なし: 上書きしない
    two = ["拾った丙を表に", "買った丙を裏に"]
    assert _day(two, "丙はどこ？", mark=True, note=True, link=True)["入口の回答"] == F.S.HOLD                  # 候補が 2 つ: 確定しない
    assert _day(a, "洗った丙はどこ？", mark=True, note=True, link=True)["入口の回答"] == "裏"                  # 後の言及で問うても同じ


def test_link_does_not_change_the_state():
    a = ["拾った丙を表に", "その丙を洗う", "洗った丙を裏に"]
    t = F.open_talk(version=F.VERSION9, mark=True)
    for s in a:
        t = F.hear(t, s, T.parse)
    before = json.dumps([t["波"]["保存"], sorted(map(str, t["波"]["鍵"].items())), t["波"]["記録"]], ensure_ascii=False, default=str)
    amp = t["波"]["器"].a.copy()
    r = F.ask(t, "拾った丙はどこ？", T.parse, links=[dict(後=[3, 3], 前=[1, 3])])
    assert r["回答"] == "裏" and r["思考の波"]["経路の使用"][0]["置き換えた組"] == [["丙〔拾う〕", "表"]]
    assert before == json.dumps([t["波"]["保存"], sorted(map(str, t["波"]["鍵"].items())), t["波"]["記録"]], ensure_ascii=False, default=str)
    assert (amp == t["波"]["器"].a).all() and not any(e.get("取り下げ") for es in t["波"]["鍵"].values() for e in es)


def test_link_use_is_copied_to_the_record_and_the_probe():
    import i49zzzzz_probe as P
    a = ["拾った丙を表に", "その丙を洗う", "洗った丙を裏に"]
    with P.watch() as marks:
        r = _day(a, "拾った丙はどこ？", mark=True, note=True, link=True)
    assert [(u["後"], u["前"], len(u["置き換えた組"])) for u in r["経路の使用"]] == [([3, 3], [1, 3], 1)]
    m = P.at(marks, L.PT_LINK)
    assert len(m) == 1 and m[0]["印"] == "使った対 1"
    assert "経路の使用" not in _day(a, "拾った丙はどこ？", mark=True, note=True)
    assert _day(["拾った丙を表に", "洗った丙を裏に"], "拾った丙はどこ？", mark=True, note=True, link=True)["経路の使用"] == []
