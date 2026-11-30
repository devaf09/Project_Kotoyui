"""I49zzzt（段 4）の図: 語の順が要る問いで、行の持ち方 3 つを比べる（正解の行が、順が逆の行より上に来る割合と、棚の全部の行の中で 1 位に成る割合）。

python tools/fig_i49zzzt_order.py [--numbers docs/numbers/i49zzzt.json] [--out docs/images/i49zzzt_order.png] [--dims 1024]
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
COL = {"属性だけ": "#9a9a9a", "隣の組": "#4878a8", "行の中の全部の組": "#5b4a8a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzt.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzt_order.png"))
    ap.add_argument("--dims", type=int, default=1024)
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run122_語の順"]
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.4), sharey=True)
    for ax, (key, title) in zip(axes, (("正解が罠より上の割合", "正解の行が、順が逆の行より上に来る割合"), ("一位が正解", "棚の全部の行の中で、正解の行が 1 位に成る割合"))):
        for g, qname in enumerate(d):
            rs = {r["持ち方"].split("・")[0]: r for r in d[qname]["結果"] if r["持ち方"].endswith(f"{a.dims} 次元")}
            for j, k in enumerate(COL):
                x = g + (j - 1) * 0.27
                ax.bar(x, rs[k][key], width=0.25, color=COL[k], label=k if g == 0 else None)
                ax.text(x, rs[k][key] + 0.015, f"{rs[k][key]:.2f}", ha="center", fontsize=8.5)
        ax.set_xticks(range(len(d)))
        ax.set_xticklabels([f"{q}\n（{d[q]['問いの数']} 問）" for q in d], fontsize=9)
        ax.set_ylim(0, 1.25)
        ax.set_title(title, fontsize=10)
    axes[0].axhline(0.5, color="gray", lw=0.8, ls=":")
    axes[0].set_ylabel("割合")
    axes[1].legend(fontsize=9, frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0))
    fig.suptitle(f"語の順が要る問い（同じ 2 語が、両方の順で出る行）。{a.dims} 次元", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
