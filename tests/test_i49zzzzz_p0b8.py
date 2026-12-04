"""I49zzzzz P0-B の続き（掲示板 #226、固定点 #227: 検索で選んだ行の参照を、役の読み出しまで保てるか）の確かめ。

文と名前はリポジトリに無いので、仕組みは自分で作った小さい資料で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b8 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_検索から役の読み出しまでの通し（#226）"]["結果"]
S, G = B.COLS


def test_mechanics_with_own_text():
    data = dict(T="朝いちばんに、甲は乙に青い箱を渡した。", N="昼には窓を開けて風を入れた。", C="次の朝に、丙は乙に青い箱を渡した。",
                問い={"問い1": "朝いちばんに青い箱を渡したのは誰？"}, 人名=["甲", "乙", "丙"], F=[f"{i} 番の札は白い札だった。" for i in range(300)])
    extra = {"問い3": "まるで関係の無いことば", "U": "甲は乙に青い箱を渡した。", "V": "丙は乙に青い箱を渡した。"}
    through = {"候補": ["甲", "乙", "丙"], "手掛かり": ["箱", "渡す"], "記録": {k: [w, "箱", "渡す"] for k, w in (("T", "甲"), ("U", "甲"), ("C", "丙"), ("V", "丙"))}}
    m = B.measure(data, extra, through)
    assert m["まとめ"][B.GIVEN] == dict(根拠の行が正しい=4, 人名が正しい=4, 同点保留=0, 該当記録なし=0, 条件の数=4)
    assert all(v[c]["参照した記憶の行"] in (None, v[c]["選んだ行"]) for v in m["条件"].values() for c in B.COLS)     # 選んだ行の記憶からだけ読む
    assert all(v[G]["出力"] == "同点保留（検索）" for k, v in m["条件"].items() if "→" in k)


def test_once_counted_through_numbers():
    c = N["条件"]
    assert [c[k][S]["選んだ行"] for k in c] == ["T", "F112", "U", "U"] and [c[k][S]["出力"] for k in c] == ["候補 1", "該当記録なし", "候補 1", "候補 1"]
    assert [c[k][G]["出力"] for k in c] == ["候補 1", "同点保留（検索）", "同点保留（検索）", "同点保留（検索）"]
    assert N["まとめ"][S] == dict(根拠の行が正しい=2, 人名が正しい=2, 同点保留=0, 該当記録なし=1, 条件の数=4)
    assert N["まとめ"][G] == dict(根拠の行が正しい=1, 人名が正しい=1, 同点保留=3, 該当記録なし=0, 条件の数=4)
    assert N["まとめ"][B.GIVEN]["人名が正しい"] == 4
