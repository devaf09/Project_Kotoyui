"""I49zzzzz P0-B の続きの図（掲示板 #303・#306、固定点 #307）: 持ち主の行だけを替えた 3 版で、第 1 回の点（09・08・根拠でない最上位の行）。

python tools/fig_i49zzzzz_p0b24.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b24.png]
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
KEY = "P0-B_持ち主の行だけを替えた3版（#303・#306）"
VN = {"A": "A 原文", "B": "B 持ち主を入れ替え", "C": "C 持ち主不明"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b24.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    cols = N["検索器"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    w = 0.26
    for ax, col in zip(axes, cols):
        for k, v in enumerate("ABC"):
            x = N["版"][v]["検索器"][col]
            sc = x["第1回"]["点"]
            top = max(s for i, s in sc.items() if i not in N["根拠"])
            names = "・".join(sorted(i for i, s in sc.items() if i not in N["根拠"] and s == top))
            bars = (("09", sc["09"], "#5b4a8a"), ("08", sc["08"], "#c9a04a"), (names, top, "#9a9a9a"))
            for j, (lab, val, c) in enumerate(bars):
                ax.bar(k + (j - 1) * w, val, width=w, color=c)
                ax.text(k + (j - 1) * w, val, lab, ha="center", va="bottom", fontsize=8)
            t2 = "・".join(x["元の問いの上位2行"]["返した行"])
            ax.text(k, -0.08 * max(sc.values()), f"上位 2 行 {t2}\n二段 {'・'.join(x['二段']['返した行'])}", ha="center", va="top", fontsize=8)
        ax.set_xticks(range(3))
        ax.set_xticklabels([VN[v] for v in "ABC"], fontsize=8)
        ax.tick_params(axis="x", pad=30)
        ax.set_title(col, fontsize=10)
        ax.set_ylabel("第 1 回の点")
    fig.suptitle("08 だけ替えた 3 版: 二段は全部 08・09。S の C だけ 08 が 3 位に落ち、上位 2 行が 09・14 に（棒 = 09・08・根拠でない最上位）", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
