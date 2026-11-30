"""I49zzzl（run93）の図: 語で選ぶ形の当たりを、3 つの表で比べる（かぎ括弧の外の語を鍵にする決まりが、表を替えると崩れる事）。

python tools/fig_i49zzzl.py [--numbers docs/numbers/i49zzzl.json] [--out docs/images/i49zzzl.png]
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
SHOW = (("履歴の全部・見出し語・全部の語", "#f4a3a3"), ("前の行だけ・見出し語・全部の語", "#999999"), ("束を引く・見出し語・全部の語", "#2ca02c"),
        ("前の行だけ・属性・全部の語", "#c9b458"), ("前の行だけ・見出し語・かぎの外", "#1f77b4"), ("束を引く・見出し語・かぎの外", "#9467bd"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzl.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzl.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    T, R = d["表"], d["当たり"]
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    w = 0.8 / len(SHOW)
    x = np.arange(len(T))
    for k, (name, col) in enumerate(SHOW):
        ax.bar(x + (k - (len(SHOW) - 1) / 2) * w, R[name], w, color=col, label=name)
    ax.axhline(0.5, color="k", lw=0.6, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{t}\n揺れ ±{s:.2f}" for t, s in zip(T, d["揺れ"])])
    ax.set_ylabel("当たり（点線は当てずっぽう）")
    ax.set_ylim(0, 1.38)
    ax.set_yticks([0, .25, .5, .75, 1])
    ax.legend(fontsize=8, ncol=2, loc="upper center")
    ax.set_title("語で選ぶ形: 「かぎ括弧の外の語を鍵にする」決まりは v2 で 1.0、前の表では当てずっぽうの辺りまで落ちる", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
