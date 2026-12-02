"""I49zzzzz 段 7 の段 2 の図: 経験に場所の語を掛けた読み（run165、閉じておいた ③④ の 24 会話）。

読み方ごとに、選んだ答えが読み手 1 / 読み手 2 / 2 人とも の許す読みに入った数を、組 ③・④ に分けて並べる。

python tools/fig_i49zzzzz_place.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_place.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODES = (("場所なし・境目 (a)", "場所なし"), ("場所あり・境目 (a)", "場所あり（主）"), ("対照: 経験の場所を入れ替え・境目 (a)", "対照: 場所を入れ替え"))
WHO = (("読み手 1", "#8e86b5"), ("読み手 2", "#b9b3d6"), ("2 人とも", "#5b4a8a"))
KEY = "読み手の許す読みとの照合（読み手 1 / 読み手 2 / 2 人とも。保留は「特定できない」を許した時だけ）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_place.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))["run165"]
    m = run[KEY]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.8))
    for ax, (grp, n, title) in zip(axes, (("③_16", 16, "③ 同じ話者のまま場面だけ替える（16）"), ("④_8", 8, "④ 似た場面での返事（8）"))):
        for i, (k, lab) in enumerate(MODES):
            vals = [int(x) for x in m[k][grp].split(" / ")]
            for j, ((wl, c), v) in enumerate(zip(WHO, vals)):
                y = i + (j - 1) * 0.26
                ax.barh(y, v, height=0.24, color=c)
                ax.text(v + 0.15, y, str(v), va="center", fontsize=8.5)
        ax.set_yticks(range(len(MODES)))
        ax.set_yticklabels([lab for _, lab in MODES], fontsize=9)
        ax.invert_yaxis()
        ax.set_xlim(0, n + 1.5)
        ax.axvline(n, color="#cccccc", lw=1)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("選んだ答えが読み手の許す読みに入った会話の数", fontsize=8.5)
    hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in WHO]
    fig.legend(hs, [w for w, _ in WHO], fontsize=8.5, frameon=False, loc="lower center", ncol=3)
    fig.suptitle("run165（段 2）: 経験に場所の語を掛ける。照会の範囲が資料の形と合わず、今いる場所の語を読めていない（場所の効果は測れていない）", fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.92))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
