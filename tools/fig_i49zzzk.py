"""I49zzzk（run92）の図: v2 の表を、ラベルを見ずに文だけ（文字の並びの重なり）で選んだ時の、読み方ごとの当たり。

python tools/fig_i49zzzk.py [--numbers docs/numbers/i49zzzk.json] [--out docs/images/i49zzzk.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SHOW = (("前の行だけ（文）", "#999999"), ("履歴の全部（文、半減期 0.5）", "#f4a3a3"), ("履歴の全部（文、無限）", "#d62728"),
        ("束を引く（文）", "#2ca02c"), ("束を引く・差（文）", "#9467bd"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzk.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzk.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    C, R = d["条件"], d["v2"]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    w = 0.8 / len(SHOW)
    x = np.arange(len(C))
    for k, (name, col) in enumerate(SHOW):
        ys = R[name]
        ax.bar(x + (k - (len(SHOW) - 1) / 2) * w, [max(y, 0.012) for y in ys], w, color=col, label=name)
    ax.axhline(0.5, color="k", lw=0.6, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{c}\n束が引いた行:\n{d['v2で束が引いた行'][c]}" for c in C], fontsize=8.5)
    ax.set_ylabel("当たり（点線は当てずっぽう。条件ごと 50 問）")
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, .25, .5, .75, 1])
    ax.legend(fontsize=8, ncol=3, loc="upper center")
    ax.set_title("v2 を文だけで選ぶ（文字の並びの重なり。比べ役）: 戻りと組み違いは当たり、「場所を言っただけ」で外れる", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
