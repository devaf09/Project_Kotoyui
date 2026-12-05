"""I49zzzzz P0-B の続きの図（掲示板 #322、固定点 #323）: 8 発話の会話で、問いに対する S・G の点と、上位 2 行・4 行の境界。

python tools/fig_i49zzzzz_p0b28.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b28.png]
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
KEY = "P0-B_短い会話で上位2行と4行（#322）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b28.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["結果"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, (col, x) in zip(axes, N.items()):
        ids = sorted(x["点"], key=int)
        t2, t4 = set(x["上位2行"]["返した行"]), set(x["上位4行"]["返した行"])
        cs = ["#5b4a8a" if i in t2 else "#c9a04a" if i in t4 else "#cccccc" for i in ids]
        ax.bar(range(len(ids)), [x["点"][i] for i in ids], color=cs)
        for k, i in enumerate(ids):
            ax.text(k, x["点"][i], f"{1 + sum(v > x['点'][i] for v in x['点'].values())} 位", ha="center", va="bottom" if x["点"][i] >= 0 else "top", fontsize=8)
        ax.axhline(0, color="black", linewidth=0.6)
        ax.set_xticks(range(len(ids)))
        ax.set_xticklabels([f"({i})" for i in ids])
        ax.set_xlabel("会話の位置")
        ax.set_title(f"{col}　上位 2 行 = 紫、上位 4 行に足された行 = 黄（4 行の返却 {x['上位4行']['返した行の数']} 行）", fontsize=9)
    axes[0].set_ylabel("問いに対する点")
    fig.suptitle("S は (8)・(3) が上位 2 行、(2) は最下位。G は (8)・(6) で、上位 4 行は 0 点の 6 行同点で全 8 行", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
