"""I49zzzzz P0-B の続き（掲示板 #210、固定点 #211: 直前の発話で引く記録が入れ替わるか）の確かめ。

評価専用の文はリポジトリに無いので、仕組みは記録の問いの文そのものを直前の発話にして確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b as P  # noqa: E402
import i49zzzzz_p0b3 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_直前の発話で記録が入れ替わるか（#210）"]["結果"]


def test_mechanics_with_own_text():
    s, _ = P.questions()
    t = P.tables(s)
    data = dict(問い="どっち？", 対=[dict(札=f"x{i}", 対="x", 対象=c, 直前発話=t["text"][c]) for i, c in enumerate(t["ids"][:2])])
    m = B.measure(data)
    assert m["入力の数"] == 5 and all(v["単独正解"] == 2 and v["両方向で切り替わった"] for v in m["対ごと"].values())
    assert all("正解順位" not in m["問い単独"][k] for k in m["問い単独"])          # 問い単独に正誤は付けない


def test_once_counted_numbers_hold_labels_only():
    assert N["入力の数"] == 9
    g = {k: (v["単独正解"], v["誤選択"], v["同点保留"], v["両方向で切り替わった"]) for k, v in N["対ごと"].items()}
    assert g["S-鍵・A 作業名あり・直前の発話 + 問い"] == g["G・A 作業名あり・直前の発話 + 問い"] == (2, 0, 0, True)
    assert g["S-鍵・B 説明のみ・直前の発話 + 問い"] == g["G・B 説明のみ・直前の発話 + 問い"] == (1, 1, 0, False)
    assert g["S-鍵・B 説明のみ・直前の発話だけ"] == (0, 2, 0, False) and g["G・B 説明のみ・直前の発話だけ"] == (0, 0, 2, False)
    assert N["問い単独"]["G"]["首位"] == ["組2_Q"] and N["問い単独"]["S-鍵"]["首位"] == ["組1_P"]
    assert "直前発話" not in json.dumps(N, ensure_ascii=False) and "文" not in N["行"]["G"][0]
