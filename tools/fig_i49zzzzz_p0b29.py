"""I49zzzzz P0-B の続きの図（掲示板 #327、固定点 #328）: 8 発話の会話で、① 首位の前後 1、② 上位 2 行とそれぞれの直前、同じ行数の平らな集合が返した行。

python tools/fig_i49zzzzz_p0b29.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b29.png]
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
KEY = "P0-B_近傍取得の2条件を別の会話に固定して当てる（#327）"
MODES = (("首位の前後1", "① 首位の前後 1"), ("上位2行とそれぞれの直前", "② 上位 2 行と直前"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b29.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["結果"]
    labels, sets = [], []
    for col, x in N.items():
        for m, name in MODES:
            y = x[m]
            labels.append(f"{col[:3]} {name}（{y['返した行の数']} 行）")
            sets.append((set(y["返した行"]), set(y["起点"])))
            fl = y["同じ行数の平ら"]
            labels.append(f"{col[:3]}   同じ行数の平ら（{fl['返した行の数']} 行{'' if fl['同じ行数に成った'] else '、同点で作れず'}）")
            sets.append((set(fl["返した行"]), set()))
    ids = [str(i) for i in range(1, 9)]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for r, (got, start) in enumerate(sets):
        for c, i in enumerate(ids):
            col = "#5b4a8a" if i in start else "#c9a04a" if i in got else "#eeeeee"
            ax.add_patch(plt.Rectangle((c, -r - 1), 0.92, 0.85, color=col))
    ax.set_xlim(0, 8)
    ax.set_ylim(-len(sets), 0)
    ax.set_xticks([c + 0.46 for c in range(8)])
    ax.set_xticklabels([f"({i})" for i in ids])
    ax.xaxis.tick_top()
    ax.set_yticks([-r - 0.58 for r in range(len(sets))])
    ax.set_yticklabels(labels, fontsize=8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("紫 = 起点、黄 = 返した行（会話の位置の順）。① は両方 (7)・(8)、S の ② は (2)・(3)・(7)・(8)、G の ② は同点で全 8 行", fontsize=9, pad=22)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
