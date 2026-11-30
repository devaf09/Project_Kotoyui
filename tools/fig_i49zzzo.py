"""I49zzzo（run97）の図: 履歴だけが違う対（v3、12 対）で、読み方ごとに、両方当たり・片方だけ・両方外れの対の数。

python tools/fig_i49zzzo.py [--numbers docs/numbers/i49zzzo.json] [--out docs/images/i49zzzo.png]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzo.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzo.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    R = d["採点用"]["読み方"]
    names = list(R)
    y = np.arange(len(names))
    both = np.array([R[n]["両方当たり"] for n in names])
    one = np.array([R[n]["片方だけ"] for n in names])
    none = np.array([R[n]["両方外れ"] for n in names])
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.barh(y, both, color="#2ca02c", label="対の両方に当たり")
    ax.barh(y, one, left=both, color="#c9c9c9", label="片方だけ（いつも同じ候補を選ぶ形）")
    ax.barh(y, none, left=both + one, color="#f4a3a3", label="両方外れ、または同点")
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlim(0, 12)
    ax.set_xticks(range(0, 13, 2))
    ax.set_xlabel("対の数（12 対。対の 2 問は、最後の 3 行と候補が同じで、前の履歴だけが違う）")
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
    ax.set_title("履歴だけが違う対: 直近だけの読み方は 0 対。人が付けた状態を持つ表は 12 対（文を読む力は別）", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
