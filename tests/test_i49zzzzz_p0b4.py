"""I49zzzzz P0-B の続き（掲示板 #214、固定点 #215: 302 行の合成資料で根拠の行を探せるか）の確かめ。

読み出し専用の文はリポジトリに無いので、仕組みは自分で作った小さい資料で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b4 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_302 行で根拠の行を探す（#214）"]["結果"]
A, U, I = B.COLS


def _toy():
    return dict(T="朝いちばんに、青い箱を棚の上に置いた。", N="昼には窓を開けて風を入れた。", C="夕方に、青い箱を机の上に置いた。",
                問い={"問い1": "朝いちばんに青い箱を置いたのはどこ？"}, 人名=["甲", "乙"], F=[f"{i} 番の札は白い札だった。" for i in range(300)])


def test_mechanics_with_own_text():
    m = B.measure(_toy())
    assert m["候補の数"] == 302 and m["まとめ"][A]["条件の数"] == 4
    assert m["まとめ"][A]["単独正解"] == 4 and m["まとめ"][U]["単独正解"] == 4
    assert all(v["近と遠で行ごとの点の最大絶対差"] == 0.0 for k, v in m["動作確認"].items() if not k.startswith(I))      # 順序を使わない列の動作確認


def test_once_counted_numbers_hold_ids_only():
    s = N["まとめ"]
    assert (s[A]["単独正解"], s[U]["単独正解"], s[I]["単独正解"], s[I]["誤選択"]) == (8, 8, 0, 8)
    assert min(s[I]["T_の順位"]) > 50
    assert all(v["近と遠で行ごとの点の最大絶対差"] == 0.0 for k, v in N["動作確認"].items() if not k.startswith(I))
    assert all(abs(v["T_の点の差_近引く遠"]) > 0.5 for k, v in N["動作確認"].items() if k.startswith(I))
    rival = [v for k, v in N["条件"].items() if k.startswith(A) and "競合有" in k]
    assert all(0 < v["T_引く最強の別の行"] < 0.1 for v in rival)
    assert N["答えの列"] == dict(評価="今回の部品では未評価", 正解行に含まれる人名候補の数=2, 人名候補の数=3, 役割の選択出力="無し")
    assert "貼って" not in json.dumps(N, ensure_ascii=False)
