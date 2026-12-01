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
