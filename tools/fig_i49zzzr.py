"""I49zzzr（run107〜109）の図: 左は学びの中（題材を抜く）と表の行での読み取り、中は問い掛けの行の読み取り（指す状態ごと）、右は対の両方当たりと混ぜ方 8 通り。

python tools/fig_i49zzzr.py [--numbers docs/numbers/i49zzzr.json] [--out docs/images/i49zzzr.png]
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


def frac(t):
    a, b = t.split("/")
    return int(a) / int(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzr.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzr.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(15.5, 4.8), gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
    L1 = d["比べ1_題材を抜く"]
    T = d["表の行の状態の読み取り"]
    labs = ["状態\n学びの中\n（題材を抜く）", "問い掛け\n学びの中\n（題材を抜く）", "状態\n合図の表の行", "状態\nv3 の行"]
    real = [frac(L1["状態の読み取り"]["本番"]["群の真ん中"]), frac(L1["問い掛けの読み取り"]["本番"]["群の真ん中"]), T["q12_cues.tsv"]["割合"], T["scene_items_v3.tsv"]["割合"]]
    null = [frac(L1["状態の読み取り"]["確かめの世界"]["群の真ん中"]), frac(L1["問い掛けの読み取り"]["確かめの世界"]["群の真ん中"]), np.nan, np.nan]
    x = np.arange(4)
    ax.bar(x - 0.19, real, 0.38, color="#1f77b4", label="本番")
    ax.bar(x + 0.19, null, 0.38, color="#c9c9c9", label="学びの印を混ぜた世界")
    ax.axhline(1 / 6, color="#d62728", ls="--", lw=1, label="当てずっぽう（6 つに 1 つ）")
    ax.set_xticks(x)
    ax.set_xticklabels(labs, fontsize=7.5)
    ax.set_ylim(0, 1)
    ax.set_ylabel("当たり（群の真ん中）")
    ax.set_title("学びの題材の中では読める。表の行には通じない", fontsize=9.5)
    ax.legend(fontsize=7, loc="upper right")
    C = d["q12の問い掛けの行だけの読み取り"]["指す状態ごと"]
    ks = list(C)
    bx.bar(np.arange(len(ks)), [frac(C[k]) for k in ks], 0.6, color=["#2ca02c" if frac(C[k]) > 0 else "#d62728" for k in ks])
    for i, k in enumerate(ks):
        bx.text(i, frac(C[k]) + 0.03, C[k], ha="center", fontsize=8)
    bx.set_xticks(np.arange(len(ks)))
    bx.set_xticklabels(ks, fontsize=8.5)
    bx.set_ylim(0, 1.15)
    bx.set_ylabel("合図の表の問い掛け（24 問）が、指す状態の通りに読めた割合")
    bx.yaxis.label.set_size(8)
    bx.set_title("「まだ済んでいない」「今やっている」は、全部「止めた」と読む", fontsize=9.5)
    P = d["比べ2_両方当たり"]["q12_cues.tsv"]
    names = ["人の状態", "文から状態", "人の状態・一番大きい向き", "文から状態・一番大きい向き"]
    y = np.arange(len(names))
    cx.barh(y, [P[n] for n in names], 0.5, color="#2ca02c", label="本番")
    for i, n in enumerate(names):
        dr = P["混ぜ方 8 通り"][n]
        cx.scatter(dr, [i + 0.38] * len(dr), s=22, color="#555555", alpha=0.6, zorder=3, label="問い掛けの例の印を混ぜた世界（8 通り）" if i == 0 else None)
    cx.set_yticks(y)
    cx.set_yticklabels(["人の状態\n（足す）", "文から状態\n（足す）", "人の状態\n（一番大きい向き）", "文から状態\n（一番大きい向き）"], fontsize=8)
    cx.invert_yaxis()
    cx.set_xlim(0, 12)
    cx.set_xlabel("合図を替えた対の、両方当たりの数（12 対）")
    cx.set_title("対の数は、印を混ぜた世界と分けられない", fontsize=9.5)
    cx.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
