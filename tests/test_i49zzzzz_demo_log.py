"""I49zzzzz 段 5 の下調べ: 日誌で教えた物・動作を、対の返事から読み出す（作り物で確かめる）。"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools"), HERE]
import i49zzzzz_demo_log as D  # noqa: E402
import i49zzzzz_task_reference as R  # noqa: E402
from test_i49zzzzz_writer_reference import conv, q  # noqa: E402


def phrase(noun, verb):
    return [(1, noun, "NOUN", 3, "obj", noun), (2, "を", "ADP", 1, "case", "を"), (3, verb, "VERB", 0, "ROOT", verb)]


def mk(i, pair, ver, x, y, noun, verb, gold):
    us = [("佐藤", q([x, "は", "？"])), ("田中", q([y, "は", "？"])), ("鈴木", phrase(noun, verb))]
    return dict(conv(i, "不明" if gold is None else f"{ver} 版", us, [x, y], gold, "完了"), 対=pair, 版=ver)


def world():
    rows = []
    for k, (x, y, (na, va), (nb, vb)) in enumerate((("橋", "門", ("板", "渡す"), ("鍵", "回す")), ("畑", "窯", ("苗", "植える"), ("薪", "くべる"))), 1):
        rows += [mk(f"p{k}a", str(k), "A", x, y, na, va, x), mk(f"p{k}b", str(k), "B", x, y, nb, vb, y), mk(f"p{k}c", str(k), "両方", x, y, "道具", "片付ける", None)]
    logs = [("橋", [phrase("板", "渡す"), phrase("道具", "片付ける")]), ("門", [phrase("鍵", "回す"), phrase("道具", "片付ける")]),
            ("畑", [phrase("苗", "植える")]), ("窯", [phrase("薪", "くべる")])]
    return rows, D.memory([{"作業": t, "語の並びたち": ps} for t, ps in logs])


def test_keys_and_memory():
    k = D.keys(phrase("板", "渡す"))
    assert k == dict(物={"板"}, 動作={"渡す"}, 組={("板", "渡す")})
    _, mem = world()
    assert mem["橋"]["物"]["板"] == 1 and mem["橋"]["日誌"] == 1 and mem["門"]["組"][("鍵", "回す")] == 1


def test_read_picks_by_taught_relation_and_holds_on_shared():
    rows, mem = world()
    assert D.read(rows[0], mem, "組だけ")[0] == "橋" and D.read(rows[1], mem, "物だけ")[0] == "門"
    t, d, seen = D.read(rows[2], mem, "物と動作と組の和")                                     # 両方の日誌に同じだけ出る物・動作: 点差 0 で保留
    assert t == R.UNDECIDABLE and d == 0 and seen
    assert D.read(rows[0], mem, "組だけ", D.rotation(rows))[0] == R.UNDECIDABLE              # 別の対の日誌を結ぶと、手掛かりが消える


def test_measure_counts_only():
    rows, mem = world()
    res = D.measure(rows, {"上限": mem})
    m = res["読み方ごと"]["上限・組だけ"]
    assert m["両方の版で正解した対"] == "2 / 2" and m["どちらにも合う版で保留できた"] == "2 / 2" and m["点差の符号が正しく替わった対"] == 2
    s = res["読み方ごと"]["上限・組だけ・" + D.SWAP]
    assert s["両方の版で正解した対"] == "0 / 2" and s["点差が動かなかった対"] == 2 and s["返事の鍵が日誌に有った会話"] == 1
    assert res["経験"]["上限"]["作業ごとの日誌の数"] == {1: 4}
    assert res["行ごと"][0]["一致した鍵の数"]["上限"] == {"正しい側": [1, 1, 1], "もう一方": [0, 0, 0]}
    e = D.evidence(rows, mem)
    assert e[0]["判定"] == "当たり" and "板" in e[0]["候補 1 と一致"] and e[0]["候補 2 と一致"] == "" and e[2]["判定"] == "保留"
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "板", "回す", "渡す", "薪"))   # 「鍵」は出力の見出しの語なので見ない


def test_agree_holds_unless_noun_and_verb_both_support():
    rows, mem = world()
    assert D.read(rows[0], mem, D.AGREE)[0] == "橋"                                           # 物も動作も橋の日誌にだけ有る
    half = mk("h", "1", "A", "橋", "門", "板", "片付ける", "橋")                              # 物は橋だけ、動作は両方の日誌に有る: 和は橋を選ぶが、揃わないので保留
    assert D.read(half, mem, "物と動作と組の和")[0] == "橋" and D.read(half, mem, D.AGREE)[0] == R.UNDECIDABLE
    assert D.read(rows[2], mem, D.AGREE)[0] == R.UNDECIDABLE


class FakeAttr:
    """語 → 向き。板と鍵は近く、苗と薪は別の向き。"""
    V = {"板": [1, 0, 0], "木材": [0.9, 0.1, 0], "鍵": [0, 1, 0], "錠前": [0.1, 0.9, 0], "道具": [0.5, 0.5, 0.1], "苗": [0, 0, 1], "薪": [0.3, 0, 0.7]}

    def of(self, w):
        import numpy as np
        v = self.V.get(w[0] if isinstance(w, tuple) else w)
        return None if v is None else np.asarray(v, dtype=np.float32)


def test_attr_points_recover_a_renamed_object():
    import i49zzzv_word_gate as G
    rows, mem = world()
    lines = {t: [(w, D.POS_N) for w in sorted(mem[t]["物"])] for t in sorted(mem)}
    voc = G.Vocab(lines, FakeAttr())
    para = mk("x", "1", "A", "橋", "門", "木材", "運ぶ", "橋")                                # 板 → 木材。完全一致は無い
    assert D.read(para, mem, "物と動作と組の和")[0] == R.UNDECIDABLE
    t, d, recs = D.read_attr(para, mem, voc)
    assert t == "橋" and d == 1 and recs[0]["近い語"][0] == "板" and recs[0]["加点先"] == "橋"
    assert D.attr_points(rows[0], mem, voc) == (0, [])                                       # 完全一致が有る物は対象にしない
    none = mk("y", "1", "A", "橋", "門", "雲", "運ぶ", "橋")                                  # 語板に無い語: 加点しない
    assert D.read_attr(none, mem, voc)[0] == R.UNDECIDABLE and D.attr_points(none, mem, voc)[1][0]["板に有る"] is False
    ev = [dict(para, ID="p1A"), dict(mk("p1B", "1", "B", "橋", "門", "錠前", "運ぶ", "門")), dict(mk("p1C", "1", "両方", "橋", "門", "雲", "運ぶ", None))]
    res, _ = D.measure_attr(ev, mem, {D.ATTR: voc})
    assert res["読み方ごと"]["基準（和）"]["片側に決まる会話"] == {"当たり": 0, "誤対象": 0, "保留": 2}
    assert res["読み方ごと"][D.ATTR]["片側に決まる会話"] == {"当たり": 2, "誤対象": 0, "保留": 0} and res["読み方ごと"][D.ATTR]["両方の版で正解した対"] == "1 / 1"
    assert res["基準からの移り"][D.ATTR]["片側に決まる会話"] == {"保留 → 当たり": 2} and res["物の内訳"][D.ATTR]["語板に無い"] == 1
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "木材", "錠前", "薪"))


def test_alias_note_replaces_only_for_same_speaker_and_word():
    say = lambda who, noun, verb, gold, i, ver: dict(conv(i, f"{ver} 版", [("佐藤", q(["橋", "は", "？"])), ("田中", q(["門", "は", "？"])), (who, phrase(noun, verb))], ["橋", "門"], gold, "完了"), 対="1", 版=ver)
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ"), phrase("柵", "運ぶ")]}])
    a, b = say("鈴木", "渡し", "運ぶ", "橋", "a", "A"), say("鈴木", "柵", "運ぶ", "門", "b", "B")
    tell = lambda tgt: [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, tgt, "NOUN", 0, "ROOT", tgt)]
    note = lambda tgt: {"1": dict(話者="鈴木", 呼び名={"渡し"}, 対応先={tgt}, 発言=tell(tgt))}
    notes = {D.NOTE_TRUE: note("板"), D.NOTE_SWAP: note("錠")}
    res, recs = D.measure_alias([a, b], mem, notes)
    for col in D.ALIAS_COLS:
        g = lambda kind: res["読み方ごと"][f"{col}・{kind}"]
        assert g(D.NOTE_NONE)["呼び名を再使用する版"] == {"当たり": 0, "誤対象": 0, "保留": 1}          # 呼び名は日誌に無い。動作は両方に在るので点差 0
        assert g(D.NOTE_TRUE)["呼び名を再使用する版"]["当たり"] == 1 and g(D.NOTE_SWAP)["呼び名を再使用する版"]["誤対象"] == 1
        assert all(g(k)["同じ動作で別の物の版"] == {"当たり": 1, "誤対象": 0, "保留": 0} for k in D.NOTE_KINDS)   # 別の物は、説明で動かない
        assert g(D.NOTE_TRUE)["両方の版で正解した対"] == "1 / 1" and g(D.NOTE_TRUE)["置き換えが起きた会話"] == {"呼び名を再使用する版": 1, "同じ動作で別の物の版": 0}
        assert res["説明なしからの移り"][f"{col}・{D.NOTE_TRUE}"]["呼び名を再使用する版"] == {"保留 → 当たり": 1}
        assert g(D.NOTE_TRUE)["置き換え先（再使用の版）"] == {"意図どおり": 1, "別の物": 0, "置き換えなし": 0}
    assert recs[f"{D.ALIAS_COLS[1]}・{D.NOTE_SWAP}"]["a"][3] == dict(候補語=["錠"], 選んだ語=["錠"])
    both = dict(notes[D.NOTE_TRUE]["1"], 発言=tell("板") + [(4, "錠", "NOUN", 3, "conj", "錠")])                 # 説明の発言に日誌の物が 2 種類: 自動は置き換えない
    t, _, used, info = D.read_alias(a, mem, both, D.ALIAS_COLS[1])
    assert t == R.UNDECIDABLE and used is False and info == dict(候補語=["板", "錠"], 選んだ語=[])
    sep = dict(both, 発言=tell("板") + [(4, "錠", "NOUN", 5, "obj", "錠"), (5, "運ぶ", "VERB", 0, "ROOT", "運ぶ")])          # 日誌の物が別の文に在る: 文を絞れば 1 種類
    assert [D.read_alias(a, mem, sep, c)[0] for c in D.ALIAS_COLS[1:]] == [R.UNDECIDABLE, "橋", "橋"]
    far = dict(both, 発言=tell("板") + [(4, "錠", "NOUN", 5, "nmod", "錠"), (5, "箱", "NOUN", 3, "conj", "箱")])              # 同じ文に 2 種類: 係り受けが近い方だけを取る
    assert [D.read_alias(a, mem, far, c)[0] for c in D.ALIAS_COLS[1:]] == [R.UNDECIDABLE, R.UNDECIDABLE, "橋"]
    tie = dict(both, 発言=[(1, "渡し", "NOUN", 0, "ROOT", "渡し"), (2, "板", "NOUN", 1, "nmod", "板"), (3, "錠", "NOUN", 1, "nmod", "錠")])
    assert D.read_alias(a, mem, tie, D.ALIAS_COLS[3])[2] is False                                               # 同点は置き換えない
    grp = D.measure_alias([a, b], mem, notes, {"1": "同じ文"})[0]["読み方ごと"][f"{D.ALIAS_COLS[3]}・{D.NOTE_TRUE}"]["説明の型ごと（再使用の版）"]
    assert grp == {"同じ文": {"当たり": 1, "誤対象": 0, "保留": 0, "意図どおりの置き換え": 1, "別の物への置き換え": 0}}
    other = say("田中", "渡し", "運ぶ", "橋", "c", "A")                                             # 別の話者が同じ語を言っても、置き換えない
    assert all(D.read_alias(other, mem, notes[D.NOTE_TRUE]["1"], col)[2] is False for col in D.ALIAS_COLS)
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "板", "渡し", "錠", "柵"))


def test_alias_note_tool_builds_notes_and_checks_material():
    import i49zzzzz_alias_note_run as A
    row = {"対": "1", "話者": "鈴", "呼び名": "渡し", "日誌の呼び名": "板", "交換先": "錠", "別の物": "柵", "出典の発言": "渡しは板だ"}
    ss = dict(A.sentences([row]))
    assert ss["説|1|換"] == "渡しは錠だ" and ss["名|1|別"] == "柵" and len(ss) == 6
    one = lambda w: [(1, w, "NOUN", 0, "ROOT", w)]
    two = lambda x, y: [(1, x, "NOUN", 3, "nsubj", x), (2, "は", "ADP", 1, "case", "は"), (3, y, "NOUN", 0, "ROOT", y)]
    sents = {"説|1|正": two("渡し", "板"), "説|1|換": two("渡し", "錠"), "名|1|呼": one("渡し"), "名|1|元": one("板"), "名|1|換": one("錠"), "名|1|別": one("柵")}
    nt, names, missing = A.build([row], sents)
    assert missing == 0 and nt[D.NOTE_SWAP]["1"]["対応先"] == {"錠"} and nt[D.NOTE_TRUE]["1"]["話者"] == "鈴"
    say = lambda noun, gold, i, ver: dict(conv(i, f"{ver} 版", [("佐", q(["橋", "は", "？"])), ("鈴", phrase(noun, "運ぶ"))], ["橋", "門"], gold, "完了"), 対="1", 版=ver)
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ"), phrase("柵", "運ぶ")]}])
    c = A.material([say("渡し", "橋", "a", "A"), say("柵", "門", "b", "B")], mem, nt, names)
    assert c["対"] == 1 and all(v == 1 for k, v in c.items() if k != "対")


def test_find_note_prefers_naming_over_work_mention():
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ"), phrase("柵", "運ぶ")]}])
    name = [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, "板", "NOUN", 0, "ROOT", "板")]                      # 名付けの文（治める述語が無い）
    work = [(1, "渡し", "NOUN", 5, "obl", "渡し"), (2, "と", "ADP", 1, "case", "と"), (3, "錠", "NOUN", 5, "obj", "錠"), (4, "を", "ADP", 3, "case", "を"), (5, "運ぶ", "VERB", 0, "ROOT", "運ぶ")]   # 作業の文（教わった動作が治める）
    chat = [(1, "天気", "NOUN", 2, "nsubj", "天気"), (2, "良い", "ADJ", 0, "ROOT", "良い")]

    def mk2(i, ver, first, second, noun, gold):
        us = [("鈴", first), ("鈴", second), ("佐", q(["橋", "は", "？"])), ("鈴", phrase(noun, "運ぶ"))]
        return dict(conv(i, f"{ver} 版", us, ["橋", "門"], gold, "完了"), 対="1", 版=ver)
    rows = [mk2("a1", "A", name, work, "渡し", "橋"), mk2("a2", "A", chat, work, "渡し", "橋"), mk2("b1", "B", name, work, "柵", "門")]
    gold = {"a1": dict(条件="説明と言及", 本物=1, 言及=2), "a2": dict(条件="言及だけ", 本物=None, 言及=2), "b1": dict(条件="説明と言及", 本物=1, 言及=2)}
    res, recs = D.measure_found(rows, mem, gold, {"1": {"板"}})
    near, pick = (res["読み方ごと"][m] for m in D.FIND_MODES[:2])
    assert near["説明と言及"]["呼び名を再使用する版"]["単なる言及から対応を作った"] == 1 and near["説明と言及"]["呼び名を再使用する版"]["誤対象"] == 1
    a = pick["説明と言及"]["呼び名を再使用する版"]
    assert a["当たり"] == 1 and a["本物の説明を選んだ"] == 1 and a["本物の説明から意図どおりの物"] == 1 and a["単なる言及を選んだ"] == 0
    b = pick["言及だけ"]["呼び名を再使用する版"]
    assert b["選択なし"] == 1 and b["単なる言及から対応を作った"] == 0 and b["保留"] == 1 and near["言及だけ"]["呼び名を再使用する版"]["誤対象"] == 1
    assert pick["説明と言及"]["同じ動作で別の物の版"] == {"当たり": 1, "誤対象": 0, "保留": 0, "置き換えが起きた": 0}
    info = recs[D.FIND_MODES[1]]["a1"][2]
    assert {k: info[k] for k in ("拾った語", "該当発言", "選んだ発言", "選んだ物")} == dict(拾った語=["渡し"], 該当発言=[1, 2], 選んだ発言=1, 選んだ物="板")
    assert a["本物の説明の扱い"] == {"通した（治める述語が無い）・物を選べた": 1} and a["単なる言及の扱い"] == {"外した（教わった動作が治める）": 1}
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "板", "渡し", "錠", "柵"))


def test_dep_path_templates_pick_naming_shape():
    name = [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, "板", "NOUN", 0, "ROOT", "板")]
    work = [(1, "渡し", "NOUN", 5, "obl", "渡し"), (2, "と", "ADP", 1, "case", "と"), (3, "錠", "NOUN", 5, "obj", "錠"), (4, "を", "ADP", 3, "case", "を"), (5, "運ぶ", "VERB", 0, "ROOT", "運ぶ")]
    assert D.dep_path(name, {"渡し"}, {"板"}) == "↑nsubj" and D.dep_path(work, {"渡し"}, {"錠"}) == "↑obl ↓obj" and D.dep_path(name, {"渡し"}, {"柵"}) is None
    sample = [(1, "あだ名", "NOUN", 3, "nsubj", "あだ名"), (2, "は", "ADP", 1, "case", "は"), (3, "本名", "NOUN", 0, "ROOT", "本名")]              # 見本は別の語。覚えるのは道だけ
    paths, n = D.learn_paths([dict(発言=sample, 呼び名={"あだ名"}, 対応先={"本名"}), dict(発言=sample, 呼び名={"無い語"}, 対応先={"本名"})])
    assert paths == {"↑nsubj"} and n == 1
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "渡す")]}, {"作業": "門", "語の並びたち": [phrase("錠", "回す"), phrase("柵", "回す")]}])
    us = [("鈴", name), ("鈴", work), ("佐", q(["橋", "は", "？"])), ("鈴", phrase("渡し", "見る"))]
    row = dict(conv("a", "A 版", us, ["橋", "門"], "橋", "完了"), 対="1", 版="A")
    info = D.find_note(row, mem, D.FIND_MODES[2], paths)                                     # 「運ぶ」は日誌に無いので、動作の見分けでは言及も通る。道の見分けは名付けの形だけを通す
    assert (info["選んだ発言"], info["選んだ物"]) == (1, "板") and D.find_note(row, mem, D.FIND_MODES[1])["選んだ発言"] is None
    res, _ = D.measure_found([row], mem, {"a": dict(条件="説明と言及", 本物=1, 言及=2)}, {"1": {"板"}}, paths)
    a = res["読み方ごと"][D.FIND_MODES[2]]["説明と言及"]["呼び名を再使用する版"]
    assert a["本物の説明の扱い"] == {"通した（見本と同じ道）・物を選べた": 1} and a["単なる言及の扱い"] == {"外した（見本に無い道）": 1} and a["当たり"] == 1


def test_diagnose_names_first_failed_condition(tmp_path):
    import i49zzzzz_alias_note_run as A
    name = [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, "板", "NOUN", 0, "ROOT", "板")]
    odd = [(1, "渡し", "VERB", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, "板", "NOUN", 0, "ROOT", "板")]                      # 同じ字でも名詞に切れていない
    work = [(1, "渡し", "NOUN", 5, "obl", "渡し"), (2, "と", "ADP", 1, "case", "と"), (3, "錠", "NOUN", 5, "obj", "錠"), (4, "を", "ADP", 3, "case", "を"), (5, "運ぶ", "VERB", 0, "ROOT", "運ぶ")]
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "渡す")]}, {"作業": "門", "語の並びたち": [phrase("錠", "回す")]}])

    def mk3(i, first):
        us = [("鈴", first), ("鈴", work), ("佐", q(["橋", "は", "？"])), ("鈴", phrase("渡し", "見る"))]
        return dict(conv(i, "A 版", us, ["橋", "門"], "橋", "完了"), 対="1", 版="A")
    gold = {i: dict(条件="説明と言及", 本物=1, 言及=2) for i in ("ok", "ng")}
    names = {"1": {"日誌の呼び名": {"板"}}}
    out = A.diagnose([mk3("ok", name), mk3("ng", odd)], mem, gold, names, {"↑nsubj"}, {"ok", "ng"}, str(tmp_path / "d.tsv"))
    assert out["ok"]["最初に外れた条件"] == "通った" and out["ok"]["本物の説明で選んだ物が意図どおり"] is True
    assert out["ng"]["最初に外れた条件"] == "本物の説明に、拾った語が名詞の見出し語として出ていない" and out["ng"]["該当発言"] == [2]
    text = (tmp_path / "d.tsv").read_text(encoding="utf-8")
    assert "拾った語 → 意図した物\t↑nsubj" in text and "渡し" in text
    assert all(w not in json.dumps(out, ensure_ascii=False) for w in ("橋", "門", "板", "渡し", "錠"))


def test_speakers_keep_their_own_meaning_of_a_shared_name():
    tell = lambda tgt: [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, tgt, "NOUN", 0, "ROOT", tgt)]
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ")]}])

    def mk4(i, order, who, gold):
        first, second = (("甲", tell("板")), ("乙", tell("錠"))) if order == "甲先" else (("乙", tell("錠")), ("甲", tell("板")))
        us = [first, second, ("問", q(["橋", "は", "？"])), (who, phrase("渡し", "運ぶ"))]
        return dict(conv(i, "版", us, ["橋", "門"], gold, "完了"), 対="1", 版="A")
    rows, meta = [], {}
    for o in ("甲先", "乙先"):
        for who, role, gold in (("甲", "甲", "橋"), ("乙", "乙", "門"), ("丙", "第三者", None)):
            i = f"{o}{who}"
            rows.append(mk4(i, o, who, gold))
            meta[i] = dict(場面="1", 順=o, 役=role)
    res, _ = D.measure_speakers(rows, mem, meta, {"1": {"甲": ["板"], "乙": ["錠"]}}, {"1": ["渡し"]}, {"↑nsubj"})
    own, anyone, ref = (res["読み方ごと"][m] for m in D.WHO_MODES)
    assert own["甲か乙が言う版"]["使った対応"]["本人の対応"] == 4 and own["甲か乙が言う版"]["作業の判定"]["当たり"] == 4
    assert own["話者だけを替えた両版で、正しい物に切り替わった（場面 × 順）"] == "2 / 2" and own["説明の順を替えても同じ結果を保てた場面"] == "1 / 1"
    assert own["第三者が言う版"]["使った対応"] == {"借りた（甲か乙の対応）": 0, "別の物": 0, "置き換えなし": 2}
    assert anyone["甲か乙が言う版"]["使った対応"]["置き換えなし"] == 4 and anyone["第三者が言う版"]["使った対応"]["置き換えなし"] == 2     # 話者を見ないと 2 つの説明が食い違い、誰にも使えない
    assert ref["甲か乙が言う版"]["使った対応"]["本人の対応"] == 4 and ref["第三者が言う版"]["使った対応"]["置き換えなし"] == 2
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "板", "渡し", "錠"))


def test_wave_readout_given_true_experiences():
    tell = lambda tgt: [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, tgt, "NOUN", 0, "ROOT", tgt)]
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ")]}])
    rows, meta = [], {}
    for o in ("甲先", "乙先"):
        first, second = (("甲", tell("板")), ("乙", tell("錠"))) if o == "甲先" else (("乙", tell("錠")), ("甲", tell("板")))
        for who, role, gold in (("甲", "甲", "橋"), ("乙", "乙", "門"), ("丙", "第三者", None)):
            us = [first, second, ("問", q(["橋", "は", "？"])), (who, phrase("渡し", "運ぶ"))]
            rows.append(dict(conv(f"{o}{who}", "版", us, ["橋", "門"], gold, "完了"), 対="1", 版="A"))
            meta[f"{o}{who}"] = dict(場面="1", 順=o, 役=role)
    res, _ = D.measure_wave(rows, mem, meta, {"1": {"甲": ["板"], "乙": ["錠"]}}, {"1": ["渡し"]}, dims=256)
    own, anyone, wave, swap, wf, sf = (res["読み方ごと"][m] for m in D.WAVE_MODES)
    assert own["甲か乙が言う版"]["使った対応"]["本人の対応"] == 4 and own["第三者が言う版"]["使った対応"]["置き換えなし"] == 2
    assert anyone["甲か乙が言う版"]["使った対応"]["置き換えなし"] == 4                                  # 2 つの経験が食い違い、誰にも使えない
    assert wave["甲か乙が言う版"]["使った対応"]["本人の対応"] == 4 and wave["話者だけを替えた両版で、正しい物に切り替わった（場面 × 順）"] == "2 / 2"
    assert swap["甲か乙が言う版"]["使った対応"]["他人の対応"] == 4
    assert swap["入れ替えで動いた先（甲か乙が言う版）"] == {"甲 → 乙の経験": 2, "乙 → 甲の経験": 2}
    g = wave["点差の大きさ"]
    assert g["甲か乙が言う版"]["一番小さい"] > 0.9 and g["第三者が言う版"]["一番大きい"] < 0.3              # 本人は差が 2 近く、第三者は混線の分だけ
    assert wf["甲か乙が言う版"]["使った対応"]["本人の対応"] == 4 and wf["第三者が言う版"]["使った対応"]["置き換えなし"] == 2      # 境目 (a): 本人はそのまま、第三者は借りない
    assert sf["甲か乙が言う版"]["使った対応"]["他人の対応"] == 4 and sf["第三者が言う版"]["使った対応"]["置き換えなし"] == 2
    third = [r["点"][D.WAVE_MODES[2]] for r in res["行ごと"] if r["役"] == "第三者"]
    assert len(third) == 2 and len({json.dumps(t, sort_keys=True) for t in third}) == 1                   # 説明の順を替えても同じ波（足す順に依らない）
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "門", "板", "渡し", "錠"))


def test_wave_pick_does_not_read_without_the_name():
    exps = {"甲": ("甲", frozenset({"渡し"}), frozenset({"板"})), "乙": ("乙", frozenset({"渡し"}), frozenset({"錠"}))}
    assert D.wave_pick(exps, "甲", {"板"}, 64) == (None, {})
    pick, sc = D.wave_pick(exps, "乙", {"渡し"}, 64)
    assert pick == "乙" and sc["乙"] > sc["甲"]


def test_wave_floor_keeps_a_third_party_from_borrowing():
    exps = {"甲": ("甲", frozenset({"渡し"}), frozenset({"板"})), "乙": ("乙", frozenset({"渡し"}), frozenset({"錠"}))}
    assert D.wave_pick(exps, "丙", {"渡し"}, 1024)[0] is not None                     # 境目なしでは第三者も借りる（run163 と同じ）
    assert D.wave_pick(exps, "丙", {"渡し"}, 1024, floor=D.WAVE_FLOOR)[0] is None
    assert D.wave_pick(exps, "甲", {"渡し"}, 1024, floor=D.WAVE_FLOOR)[0] == "甲"


def test_wave_floor_needs_a_score_strictly_above_it():
    exps = {"甲": ("甲", frozenset({"渡し"}), frozenset({"板"})), "乙": ("乙", frozenset({"渡し"}), frozenset({"錠"}))}
    pick, sc = D.wave_pick(exps, "甲", {"渡し"}, 1024)
    assert D.wave_pick(exps, "甲", {"渡し"}, 1024, floor=sc["甲"])[0] is None          # 等しいのは超えない
    assert D.wave_pick(exps, "甲", {"渡し"}, 1024, floor=sc["甲"] - 1e-3)[0] == "甲"


def test_names_can_be_taken_regardless_of_part_of_speech():
    import i49zzzzz_alias_note_run as A
    row = {"対": "1", "話者": "鈴", "呼び名": "渡し", "日誌の呼び名": "板", "交換先": "錠", "別の物": "柵", "出典の発言": "渡しは板だ"}
    one = lambda w, pos="NOUN": [(1, w, pos, 0, "ROOT", w)]
    sents = {"名|1|呼": one("渡し", "ADJ"), "名|1|元": one("板"), "名|1|換": one("錠", "ADJ"), "名|1|別": one("柵")}
    _, names, _ = A.build([row], sents)
    assert names["1"]["呼び名"] == set() and names["1"]["交換先"] == set()                 # 今まで: 単独で形容詞に成った名前は空（run164 の場面 2・3）
    _, names, _ = A.build([row], sents, A.NAME_POS)
    assert names["1"]["呼び名"] == {"渡し"} and names["1"]["交換先"] == {"錠"} and names["1"]["日誌の呼び名"] == {"板"}


def test_place_pick_scale_and_fallback():
    e = {"甲": ("甲", frozenset({"渡し"}), frozenset({"板"})), "乙": ("乙", frozenset({"渡し"}), frozenset({"錠"}))}
    pl = {"甲": {"工房"}, "乙": {"倉庫"}}
    pick, sc = D.place_pick(e, pl, "甲", {"渡し"}, {"工房", "今日"}, 1024)
    assert pick == "甲" and sc["甲"] > 0.9 and abs(sc["乙"]) < 0.2                 # 同じ場所: 尺度は経験 1 件の大きさのまま
    assert D.place_pick(e, pl, "甲", {"渡し"}, {"倉庫", "今日"}, 1024)[0] is None    # 本人が他方の場所: 話者も場所も掛けるので、どちらとも合わない
    assert D.place_pick(e, pl, "甲", {"渡し"}, {"台所", "今日"}, 1024)[0] == "甲"    # 知らない場所の語だけ: 場所の項を掛けない（話者 × 呼び名 と同じ）
    assert D.place_pick(e, pl, "甲", {"渡し"}, set(), 1024)[0] == D.wave_pick(e, "甲", {"渡し"}, 1024, floor=D.WAVE_FLOOR)[0]
    assert D.place_pick(e, pl, "丙", {"渡し"}, {"工房"}, 1024)[0] is None
    assert D.place_pick(e, pl, "甲", {"渡し"}, {"工房"}, 1024, swap=True)[0] is None  # 対照: 場所を入れ替えると合わない


def test_measure_place_uses_place_words_after_the_explanations():
    tell = lambda tgt: [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, tgt, "NOUN", 0, "ROOT", tgt)]
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ")]}])
    rows, meta = [], {}
    for o, where in enumerate(("工房", "倉庫", "台所")):
        for who, role, gold in (("甲", "甲", "橋"), ("乙", "乙", "門"), ("丙", "第三者", None)):
            us = [("甲", tell("板")), ("乙", tell("錠")), ("問", q([where, "で", "橋", "は", "？"])), (who, phrase("渡し", "運ぶ"))]
            i = f"{where}{who}"
            rows.append(dict(conv(i, "版", us, ["橋", "門"], gold, "完了"), 対="1", 版="A"))
            meta[i] = dict(場面="1", 順=str(o), 役=role)
    res, _ = D.measure_place(rows, mem, meta, {"1": {"甲": ["板"], "乙": ["錠"]}}, {"1": ["渡し"]}, {"1": {"甲": {"工房"}, "乙": {"倉庫"}}}, dims=1024)
    by = {r["ID"]: r["使った対応"] for r in res["行ごと"]}
    none, place, swap = D.PLACE_MODES
    assert by["工房甲"][place] == "本人の対応" and by["倉庫乙"][place] == "本人の対応"
    assert by["倉庫甲"][place] == "置き換えなし" and by["工房乙"][place] == "置き換えなし"          # 本人が他方の場所: どちらとも合わない
    assert by["台所甲"][place] == "本人の対応" and by["倉庫甲"][none] == "本人の対応"               # 知らない場所 / 場所なし は 話者 × 呼び名 だけ
    assert all(by[f"{w}丙"][m] == "置き換えなし" for w in ("工房", "倉庫", "台所") for m in D.PLACE_MODES)
    assert by["工房甲"][swap] == "置き換えなし" and res["場所の手掛かりが在る会話"] == 6
    text = json.dumps({k: v for k, v in res.items() if k != "行ごと"} | {"行ごと": [{k: v for k, v in r.items() if k != "ID"} for r in res["行ごと"]]}, ensure_ascii=False)
    assert all(w not in text for w in ("橋", "門", "板", "渡し", "錠", "工房", "倉庫", "台所"))                # 試しの ID は場所の語で作ったので除く


def test_place_words_not_matching_give_the_same_scores_as_no_place():
    e = {"甲": ("甲", frozenset({"渡し"}), frozenset({"板"})), "乙": ("乙", frozenset({"渡し"}), frozenset({"錠"}))}
    pl = {"甲": {"工房"}, "乙": {"倉庫"}}
    base = D.place_pick(e, pl, "甲", {"渡し"}, set(), 1024, symbols=sorted({"甲", "乙", "渡し", "板", "錠", "工房", "倉庫", "作業場", "台所"}))
    near = D.place_pick(e, pl, "甲", {"渡し"}, {"作業場"}, 1024, symbols=sorted({"甲", "乙", "渡し", "板", "錠", "工房", "倉庫", "作業場", "台所"}))   # 意味は近いが見出し語が一致しない
    far = D.place_pick(e, pl, "甲", {"渡し"}, {"台所"}, 1024, symbols=sorted({"甲", "乙", "渡し", "板", "錠", "工房", "倉庫", "作業場", "台所"}))    # 無関係で一致しない
    assert near == base and far == base and base[0] == "甲"


def test_place_range_can_skip_the_explanations():
    tell = lambda tgt, where: [(1, "渡し", "NOUN", 3, "nsubj", "渡し"), (2, "は", "ADP", 1, "case", "は"), (3, tgt, "NOUN", 0, "ROOT", tgt), (4, where, "NOUN", 3, "obl", where)]
    mem = D.memory([{"作業": "橋", "語の並びたち": [phrase("板", "運ぶ")]}, {"作業": "門", "語の並びたち": [phrase("錠", "運ぶ")]}])
    us = [("問", q(["倉庫", "で", "？"])), ("甲", tell("板", "工房")), ("乙", tell("錠", "倉庫")), ("問", q(["橋", "は", "？"])), ("乙", phrase("渡し", "運ぶ"))]
    rows = [dict(conv("x", "版", us, ["橋", "門"], "門", "完了"), 対="1", 版="A")]
    meta = {"x": dict(場面="1", 順="1", 役="乙")}
    args = (rows, mem, meta, {"1": {"甲": ["板"], "乙": ["錠"]}}, {"1": ["渡し"]}, {"1": {"甲": {"工房"}, "乙": {"倉庫"}}})
    old, _ = D.measure_place(*args, dims=1024)
    new, _ = D.measure_place(*args, dims=1024, skip_notes=True)
    assert new["行ごと"][0]["使った対応"][D.PLACE_MODES[1]] == "本人の対応"                     # 1 番目の発話の場所（倉庫）を読む
    assert old["行ごと"][0]["点"][D.PLACE_MODES[1]] is not None
