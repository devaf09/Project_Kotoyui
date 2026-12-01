"""I49zzzr の図: 状態の有る言い換えを学びに足すと、別の言い換えが読めるか（run142）。

左: 当たりの数（18 文中）。棒の組 = 切り方 × 当て方、色 = 元の例だけ / 言い換えを足す。
右: 状態ごとの当たり（各 6 文中）。同じ並び。

python tools/fig_i49zzzr_paraphrase.py [--numbers docs/numbers/i49zzzr_neutral.json] [--out docs/images/i49zzzr_paraphrase.png]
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
KEY = "run142_状態の有る言い換えを学びに足す"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzr_neutral.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzr_paraphrase.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    s = d["まとめ"]
    groups = [(c, m) for c in s for m in s[c]]
    conds = ("元の例だけ", "言い換えを足す")
    cols = {"元の例だけ": "#9a9a9a", "言い換えを足す": "#5b4a8a"}
    states = list(d["状態ごとの数"]["評価の文"])
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 4.9), gridspec_kw={"width_ratios": [1, 1.9]})
    ax = axes[0]
    for i, (c, m) in enumerate(groups):
        for j, k in enumerate(conds):
            v = s[c][m][k]["当たり"]
            x = i + (j - 0.5) * 0.36
            ax.bar(x, v, 0.34, color=cols[k], label=k if i == 0 else None)
            ax.text(x, v + 0.25, str(v), ha="center", fontsize=9)
    ax.axhline(18, color="gray", lw=0.8, ls=":")
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([f"{'全部' if c.startswith('全部') else '抜く'}\n{'近い行' if m == '一番近い行' else '真ん中'}" for c, m in groups], fontsize=8.5)
    ax.set_ylim(0, 22.5)
    ax.set_yticks(range(0, 19, 6))
    ax.set_ylabel("当たり（18 文中）")
    ax.set_title("3 つの状態の合計", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left", ncol=2)
    ax = axes[1]
    xs, labels = [], []
    for q, st in enumerate(states):
        for i, (c, m) in enumerate(groups):
            for j, k in enumerate(conds):
                v = int(s[c][m][k]["状態ごとの当たり"][st].split("/")[0])
                x = q * (len(groups) + 0.8) + i + (j - 0.5) * 0.36
                ax.bar(x, v, 0.34, color=cols[k])
                ax.text(x, v + 0.1, str(v), ha="center", fontsize=8)
            xs.append(q * (len(groups) + 0.8) + i)
            labels.append(f"{'全部' if c.startswith('全部') else '抜く'}\n{'近い行' if m == '一番近い行' else '真ん中'}")
        ax.text(q * (len(groups) + 0.8) + (len(groups) - 1) / 2, 6.75, st, ha="center", fontsize=10)
    ax.axhline(6, color="gray", lw=0.8, ls=":")
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylim(0, 7.5)
    ax.set_yticks(range(0, 7, 2))
    ax.set_ylabel("当たり（各 6 文中）")
    ax.set_title("状態ごと", fontsize=10)
    fig.suptitle("状態の有る言い換え 18 文を学びに足して、別の言い換え 18 文を読む（run142）\n全部 = 全部の題材で学ぶ、抜く = 評価の文の題材を抜く。近い行 = 一番近い行、真ん中 = 群の真ん中", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
