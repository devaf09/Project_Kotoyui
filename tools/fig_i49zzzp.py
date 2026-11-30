"""I49zzzp（run98・99）の図: 文から状態を当てる 3 つの当て方。左は状態の当たり、右は対の両方に当たった数。

python tools/fig_i49zzzp.py [--numbers docs/numbers/i49zzzp.json] [--out docs/images/i49zzzp.png]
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
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzp.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzp.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    R = d["当て方"]
    names = list(R)
    x = np.arange(len(names))
    w = 0.36
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.6))
    for ax, key, title in ((axs[0], "作業の状態", "作業の状態（無し・進行中・完了・中断）"), (axs[1], "移動の状態", "移動の状態（到着か、それ以外か）")):
        ax.bar(x - w / 2, [R[n]["本番"][key + "の当たり"] for n in names], w, color="#1f77b4", label="本番")
        ax.bar(x + w / 2, [R[n]["確かめの世界"][key + "の当たり"] for n in names], w, color="#c9c9c9", label="確かめの世界（学びの印を入れ替え）")
        ax.axhline(d["一番多い状態を答える線"][key], color="#d62728", ls="--", lw=1, label="一番多い状態を答えるだけの線")
        ax.set_xticks(x)
        ax.set_xticklabels(names, fontsize=9)
        ax.set_ylim(0, 1)
        ax.set_ylabel("行の当たり（210 行）")
        ax.set_title(title, fontsize=10)
    axs[0].legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    ax = axs[2]
    ax.bar(x - w / 2, [R[n]["本番"]["両方当たり"] for n in names], w, color="#2ca02c", label="本番")
    ax.bar(x + w / 2, [R[n]["確かめの世界"]["両方当たり"] for n in names], w, color="#c9c9c9", label="確かめの世界")
    ax.axhline(12, color="#555555", ls=":", lw=1, label="人が付けた状態の表（12 対）")
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=9)
    ax.set_ylim(0, 13)
    ax.set_ylabel("両方に当たった対の数（12 対）")
    ax.set_title("当てた状態を、状態の表に入れた時", fontsize=10)
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("文から状態を当てる（v3、対を 1 つずつ抜く）: 作業の状態は線を少し超える。移動の状態は線に届かない。対は 12 の内 5", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
