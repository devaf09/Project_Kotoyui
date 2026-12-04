"""I49zzzzz P0-B の続きの図（掲示板 #268、固定点 #269）: 問いの言い換えで、操作 05 と効果 06 の点と順位がどう変わったか。

python tools/fig_i49zzzzz_p0b18.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b18.png]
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
KEY = "P0-B_問いの言い換えの小さな対照（#268）"
ROLE = {"05": "操作 05", "06": "効果 06"}
COL = {"元": "#5b4a8a", "言い換え": "#c9a04a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b18.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["結果"]
    qs = list(res)
    cols = list(res[qs[0]])
    fig, axes = plt.subplots(1, len(cols), figsize=(11, 4.4))
    for ax, col in zip(axes, cols):
        top = 0.0
        for k, i in enumerate(ROLE):
            for j, q in enumerate(qs):
                r = res[q][col]["行"][i]
                x = k * 3 + j
                ax.bar(x, r["点"], color=COL[q], width=0.85, label=q if k == 0 else None)
                lo, hi = r["順位の範囲"]
                top = max(top, r["点"])
                rank = f"{lo} 位" if lo == hi else f"{lo}〜{hi} 位"
                ax.text(x, r["点"], f"{rank}\n{r['予算で']}", ha="center", va="bottom", fontsize=8.5)
        ax.set_xticks([0.5, 3.5])
        ax.set_xticklabels(list(ROLE.values()))
        ax.set_ylim(0, top * 1.3 if top else 1)
        b = res[qs[0]][col]["予算"]
        ax.set_title(f"{col}（予算 {b} 行）", fontsize=10)
        ax.set_ylabel("点")
        ax.legend(fontsize=8.5, title="問い", title_fontsize=8.5)
    fig.suptitle("場所を示す修飾を外した言い換えで、効果の行 06 は予算に残るか（棒の上 = 順位の範囲と予算での扱い）", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
