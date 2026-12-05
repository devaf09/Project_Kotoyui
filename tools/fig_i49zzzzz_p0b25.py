"""I49zzzzz P0-B の続きの図（掲示板 #309・#311、固定点 #312）: 渡す物（08 全文・対象の部分・取り違えの部分）ごとの 3 候補の S の点（棒）と G の点（数字）。

python tools/fig_i49zzzzz_p0b25.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b25.png]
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
KEY = "P0-B_対象の部分を渡した時の候補の区別（#309・#311）"
VN = {"A": "A 原文", "B": "B 持ち主を入れ替え", "C": "C 持ち主不明"}
COL = ("#5b4a8a", "#c9a04a", "#9a9a9a")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b25.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    S, G = N["検索器"]
    cands = N["候補"]
    inputs = list(N["版"]["A"])
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
    w = 0.26
    for ax, v in zip(axes, "ABC"):
        for k, inp in enumerate(inputs):
            y = N["版"][v][inp]
            for j, c in enumerate(cands):
                s = y["検索器"][S]["点"][c]
                g = y["検索器"][G]["点"][c]
                hit = c == y["対象に合う候補"]
                ax.bar(k + (j - 1) * w, s, width=w, color=COL[j], edgecolor="black" if hit else "none", linewidth=1.4)
                ax.text(k + (j - 1) * w, max(s, 0) + 0.01, f"G{g:g}", ha="center", va="bottom", fontsize=7)
        ax.axhline(0, color="black", linewidth=0.6)
        ax.set_xticks(range(len(inputs)))
        ax.set_xticklabels(inputs, fontsize=8)
        ax.set_title(VN[v], fontsize=10)
    axes[0].set_ylabel("S の点（棒）。数字 = G の点")
    from matplotlib.patches import Patch
    axes[0].legend(handles=[Patch(color=COL[j], label=c) for j, c in enumerate(cands)] + [Patch(facecolor="white", edgecolor="black", label="対象に合う候補")], fontsize=8, loc="upper left")
    fig.suptitle("対象の部分を渡すと S・G とも対象に合う候補が首位（黒枠）。08 全文では A が外れ、取り違えの部分では取り違えた物の候補", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
