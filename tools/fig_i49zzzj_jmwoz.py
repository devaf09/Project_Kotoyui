"""I49zzzj（run87・88）の図: 人が付けた対話の状態で、前の場面の値を外れの候補にした時の当たり。半減期ごと。

python tools/fig_i49zzzj_jmwoz.py [--numbers docs/numbers/i49zzzj_jmwoz.json] [--out docs/images/i49zzzj_jmwoz.png]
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
SHOW = (("前の行だけ", "#888888", "--"), ("席ごとの最新の値", "#1f77b4", "-"), ("物を除く", "#2ca02c", "-"),
        ("役割別の数え", "#d62728", "-"), ("目標を除く", "#9467bd", "-"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzj_jmwoz.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzj_jmwoz.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    H = d["半減期"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, key in zip(axs, ("run87", "run88")):
        r = d[key]
        for name, col, ls in SHOW:
            ys = r["前の場面"][name]
            xs = [i for i, y in enumerate(ys) if y is not None]
            ax.plot(xs, [ys[i] for i in xs], ls, color=col, marker="o", ms=4, label=name)
        ax.axhline(0.5, color="k", lw=0.6, ls=":")
        ax.set_xticks(range(len(H)))
        ax.set_xticklabels(["無限" if h == "inf" else h for h in H])
        ax.set_xlabel("半減期（行）")
        ax.set_title(f"{r['区分']}（{r['問']['続く前の場面']} 問、場面の長さの中央 {r['場面の長さ']['中央']:.0f} 行）", fontsize=10)
        ax.set_ylim(0.2, 1.04)
        ax.grid(alpha=0.3)
    axs[0].set_ylabel("当たり（点線は当てずっぽう）")
    axs[0].legend(fontsize=8, loc="lower left")
    fig.suptitle("JMultiWOZ の人が付けた状態: 外れの候補が「前の場面の値」の時、数えは長く持つほど外れる", fontsize=11)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
