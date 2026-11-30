"""I49zzzr（run114）の図: 言い換えの 18 文の読み取り。学びの例 3 通りの当たりと、印を混ぜた世界の当たり。

python tools/fig_i49zzzr_variants.py [--numbers docs/numbers/i49zzzr.json] [--out docs/images/i49zzzr_variants.png]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzr.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzr_variants.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run114_言い換えの版"]["言い換えの読み取り（18 文）"]
    names = list(d)
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    for i, n in enumerate(names):
        ax.bar(i, d[n]["当たり"], width=0.5, color="#4878a8", label="本番" if i == 0 else None)
        ms = d[n]["混ぜ方ごと"]
        xs = [i + 0.29 + 0.022 * k for k in range(len(ms))]
        ax.scatter(xs, ms, color="#c0504d", s=22, zorder=3, label="印を混ぜた世界（1 点が 1 通り）" if i == 0 else None)
        ax.text(i, d[n]["当たり"] + 0.3, str(d[n]["当たり"]), ha="center", fontsize=11)
        ax.text(i, 0.5, "版 1・2・3: " + "・".join(map(str, d[n]["版ごと"])), ha="center", fontsize=8.5, color="white")
    ax.axhline(3, color="gray", lw=0.8, ls=":", label="当てずっぽう（6 つに 1 つ）")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels([n.replace("（", "\n（") for n in names])
    ax.set_ylim(0, 19.5)
    ax.set_yticks(range(0, 19, 3))
    ax.set_ylabel("当たった文の数（18 文の内）")
    ax.set_title("言い換えの 18 文が指す状態を読む（run114）。学びの例を足す前と後", fontsize=11)
    ax.legend(loc="upper left", fontsize=8.5, frameon=False)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
