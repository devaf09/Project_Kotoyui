"""I49zzzj（run89・91）の図: 作ってもらった v2 の表（寄り道、交互、言うだけ、組み違い）での、読み方ごとの当たり。

python tools/fig_i49zzzj_v2.py [--numbers docs/numbers/i49zzzj_v2.json] [--out docs/images/i49zzzj_v2.png]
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
SHOW = (("前の行だけ", "#999999"), ("席ごとの最新の値", "#1f77b4"), ("役割別の数え（半減期 1）", "#f4a3a3"), ("役割別の数え（無限）", "#d62728"),
        ("組の数え（半減期 1）", "#9467bd"), ("手掛かりで束を引く", "#2ca02c"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzj_v2.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzj_v2.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    C, R = d["条件"], d["run89_91a"]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    w = 0.8 / len(SHOW)
    x = np.arange(len(C))
    for k, (name, col) in enumerate(SHOW):
        ys = R[name]
        ax.bar(x + (k - (len(SHOW) - 1) / 2) * w, [max(y, 0.012) for y in ys], w, color=col, label=name)
    ax.axhline(0.5, color="k", lw=0.6, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{c}\n最後の行で分かる席:\n{d['最後の行で分かっている席'][c]}" for c in C], fontsize=8.5)
    ax.set_ylabel("当たり（点線は当てずっぽう。条件ごと 50 問）")
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, .25, .5, .75, 1])
    ax.legend(fontsize=8, ncol=3, loc="upper center")
    ax.set_title("作ってもらった表 v2: 席をばらばらに持つ読み方は戻りで外れ、束で持って手掛かりから引くと当たる（ラベルの段）", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
