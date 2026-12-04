"""I49zzzzz P0-B の続きの図（掲示板 #276、固定点 #277）: 未知の事例の 2 版で、過去の事例 甲・乙 の点と点差。

python tools/fig_i49zzzzz_p0b20.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b20.png]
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
KEY = "P0-B_類推に使える過去の事例の検索（#276）"
LAB = {"甲": "甲（支えの関係・語は違う）", "乙": "乙（留め具の関係・語は似る）"}
COL = {"甲": "#5b4a8a", "乙": "#c9a04a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b20.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    res, right = N["結果"]["版"], N["既定の正解"]
    vs = list(res)
    cols = list(res[vs[0]])
    fig, axes = plt.subplots(1, len(cols), figsize=(11, 4.6))
    for ax, col in zip(axes, cols):
        top = 0.0
        for k, v in enumerate(vs):
            e = res[v][col]["事例"]
            for j, c in enumerate(("甲", "乙")):
                x = k * 3 + j
                ax.bar(x, e[c]["点"], color=COL[c], width=0.85, label=LAB[c] if k == 0 else None)
                top = max(top, e[c]["点"])
                ax.text(x, e[c]["点"], f"{e[c]['順位の範囲'][0]} 位" + ("\n（関係が同じ）" if right[v] == c else ""), ha="center", va="bottom", fontsize=8.5)
            gap = e["乙"]["点"] - e["甲"]["点"]
            ax.text(k * 3 + 0.5, -0.12, f"点差（乙−甲）{gap:.4g}", ha="center", va="top", fontsize=8.5, transform=ax.get_xaxis_transform())
        ax.set_xticks([0.5, 3.5])
        ax.set_xticklabels(vs)
        ax.tick_params(axis="x", pad=2)
        ax.set_ylim(0, top * 1.35)
        ax.set_title(col, fontsize=10)
        ax.set_ylabel("点")
        ax.legend(fontsize=8, loc="upper left")
    fig.suptitle("関係が変わっても、語が似る事例 乙 が両版で 1 位（点差は対照版で広がる）", fontsize=10.5)
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.17)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
