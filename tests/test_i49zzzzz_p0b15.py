"""I49zzzzz P0-B の続き（掲示板 #258、封 #259、開封前の判定 #260: 未知の道具の盲検）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめ、一度だけ数えた行の集合は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b15 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_未知の道具の盲検（#258）"]["結果"]


def test_merge_and_outputs_with_own_text():
    assert B.merge_same({"A": ["01", "02"], "B": ["01", "02"], "C": ["03"]}) == [(["A", "B"], ["01", "02"]), (["C"], ["03"])]
    r = {f"{i + 1:02d}": x for i, x in enumerate(["甲は箱を開けた。", "乙は箱を閉じた。", "丙は窓を開けた。"] + [f"{i} 番の札。" for i in range(13)])}
    out = B.outputs(r, "箱を開けたのは誰？", B.TAGS)
    assert set(out) == set(B.TAGS) and all("01" in v for v in out.values())


def test_once_counted_blind_rows():
    q = N["問い"]
    assert q["用途"]["札ごと"] == {"A": ["04", "13"], "B": ["03", "04", "05", "13"], "C": ["04", "13"], "D": ["04", "08"]}
    assert q["素材"]["札ごと"] == {"A": ["04", "05"], "B": ["03", "04", "05", "07", "13"], "C": ["04", "13"], "D": ["04", "08"]}
    least = N["根拠"]["用途"]["最小"]
    assert not any(set(least) <= set(v) for v in q["用途"]["札ごと"].values())
    assert all("06" not in v for v in q["用途"]["札ごと"].values())
    assert all(set(N["根拠"]["素材"]["最小"]) <= set(v) for v in q["素材"]["札ごと"].values())
