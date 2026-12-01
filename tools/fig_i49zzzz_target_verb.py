"""I49zzzz の図: 対象に掛かる述語と後ろの言い方から、状態を学ぶ（run147）。

左: 条件ごとの当たり（24 照会）を、群（E01〜03 = 学びと同じ言い方、E04〜06 = 言い方も言い換え）に分けて。ひし形 = 確かめの世界（学びの印を並べ替えた時）。
右: 条件ごとの「文の中の 2 照会が両方当たり」（12 文中）と「題材の全部の照会が当たり」（6 題材中）。

python tools/fig_i49zzzz_target_verb.py [--numbers docs/numbers/i49zzzz_target_verb.json] [--out docs/images/i49zzzz_target_verb.png]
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
KEY = "run147_評価の表に1回だけ"
SHORT = {"A 人の述語側を渡す": "A 人の述語側\nを渡す", "B 本文から拾う": "B 本文から\n拾う", "比べ役 1 文全体": "比べ役 1\n文全体", "比べ役 2 対象を含む区切り": "比べ役 2\n対象を含む区切り"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzz_target_verb.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzz_target_verb.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))[KEY]["条件ごと"]
    conds = list(d)
    groups = list(d[conds[0]]["群ごと"])
    labels = ("E01〜03（学びと同じ言い方を、新しい対象へ）", "E04〜06（言い方も言い換え）")
    cols = ("#9d91c9", "#3b2f63")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 5.0), gridspec_kw=dict(width_ratios=[1.35, 1]))
    for j, g in enumerate(groups):
        for i, c in enumerate(conds):
            r = d[c]["群ごと"][g]
            x = i + (j - 0.5) * 0.38
            ax.bar(x, r["当たり"], 0.36, color=cols[j], label=labels[j] if i == 0 else None)
            ax.text(x, r["当たり"] + 0.25, str(r["当たり"]), ha="center", fontsize=9)
            ax.scatter([x], [r["確かめの世界の当たり"]], marker="D", s=28, color="#d9822b", zorder=3, label="確かめの世界（印を並べ替え）" if i == 0 and j == 0 else None)
    ax.axhline(12, color="gray", lw=0.8, ls=":")
    ax.set_xticks(range(len(conds)))
    ax.set_xticklabels([SHORT[c] for c in conds], fontsize=9)
    ax.set_ylim(0, 16.5)
    ax.set_yticks(range(0, 13, 3))
    ax.set_ylabel("当たり（各群 12 照会中）")
    ax.set_title("状態の当たり（読み方は同じ。評価の側の渡し方だけを替える）", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right")
    parts = (("文の中の 2 照会が両方当たり", "#4a7aa8", 12), ("題材の全部の照会が当たり", "#c0504d", 6))
    for j, (k, col, n) in enumerate(parts):
        for i, c in enumerate(conds):
            v = int(d[c][k].split("/")[0])
            x = i + (j - 0.5) * 0.38
            bx.bar(x, v / n, 0.36, color=col, label=f"{k}（{n} 中）" if i == 0 else None)
            bx.text(x, v / n + 0.02, d[c][k].replace(" ", ""), ha="center", fontsize=8.5)
    bx.set_xticks(range(len(conds)))
    bx.set_xticklabels([SHORT[c] for c in conds], fontsize=9)
    bx.set_ylim(0, 1.3)
    bx.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    bx.set_ylabel("割合")
    bx.set_title("1 つの文の 2 つの作業 / 対象名を入れ替えた文も", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="upper right")
    fig.suptitle("対象に掛かる述語と後ろの言い方から、状態を学ぶ（学び 24 照会、評価 24 照会、1 回だけ当てた。run147）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
