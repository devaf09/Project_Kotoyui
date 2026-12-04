"""I49zzzzz P0-B の続きの図（掲示板 #232、固定点 #233）: 16 行・2 束の短い診断で、T の束と C の束の親の点。

python tools/fig_i49zzzzz_p0b10.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b10.png]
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
KEY = "P0-B_16行2束の短い診断（#232）"
NAMES = {"版1": "版 1\n[X+T][Y+C]", "版2": "版 2\n[Y+C][X+T]", "版3": "版 3\n[X+C][Y+T]", "版4": "版 4\n[Y+T][X+C]"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b10.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["版"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax, kind in zip(axes, ("数え", "行の鍵の和")):
        for x, name in enumerate(res):
            v = res[name][kind]
            for dx, r, col in ((-0.2, "T", "#5b4a8a"), (0.2, "C", "#b5443a")):
                ax.bar(x + dx, v["点"][r], 0.38, color=col, label=f"{r} の束（正解は T）" if (x == 0 and r == "T") else ("C の束" if x == 0 else None))
                ax.text(x + dx, v["点"][r], f"{v['点'][r]:.3f}\n分子 {v['分子'][r]:.0f}\n分母 {v['分母'][r]:.1f}", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(len(res)))
        ax.set_xticklabels([NAMES[n] for n in res])
        ax.set_ylim(0, max(max(res[n][kind]["点"].values()) for n in res) * 1.35)
        ax.set_ylabel("親の点（分子 ÷ 分母）")
        ax.set_title(f"親 = {kind}: 4 版とも T の束が単独首位、葉で T を選んだ")
        ax.legend(loc="upper right", fontsize=9)
    fig.suptitle("16 行・2 束（8 行ずつ）の合成診断。同じ 16 行の並び替えで、独立 4 問ではない。X = F001〜F007、Y = F294〜F300", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
