"""I49zzzt（段 1）の図: 節の波 1 本に語を足した時、入っている語と入っていない語を分けられる割合（足した数 × 次元）。

python tools/fig_i49zzzt.py [--numbers docs/numbers/i49zzzt.json] [--out docs/images/i49zzzt.png]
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
COL = {256: "#c0504d", 1024: "#4878a8", 4096: "#5b4a8a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzt.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzt.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["節に足して良い数"]
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    for dim, c in COL.items():
        rows = [x for x in d if x["次元"] == dim]
        ax.plot(range(len(rows)), [x["分けられる割合"] for x in rows], color=c, marker="o", label=f"{dim} 次元")
        for i, x in enumerate(rows):
            if x["足した数"] == dim:
                ax.scatter([i], [x["分けられる割合"]], s=110, facecolors="none", edgecolors=c, linewidths=1.5)
    ns = [x["足した数"] for x in d if x["次元"] == 256]
    ax.axhline(0.5, color="gray", lw=0.8, ls=":")
    ax.text(0.02, 0.515, "分けられない（半々）", fontsize=8, color="gray")
    ax.set_xticks(range(len(ns)))
    ax.set_xticklabels([f"{n:,}" for n in ns])
    ax.set_xlabel("節の波 1 本に足した語の数（丸囲みは、足した数 = 次元）")
    ax.set_ylabel("入っている語と入っていない語を\n分けられる割合")
    ax.set_ylim(0.45, 1.03)
    ax.set_title("幅の決まった波 1 本に、どこまで足して良いか（作り物）", fontsize=11)
    ax.legend(fontsize=9, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.12))
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
