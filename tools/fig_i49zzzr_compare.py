"""I49zzzr の図: 状態を変えない文を、言い方の違う 2 組（相づち・道具の文 / 雑談）で足して比べる（run136）。

左 2 枚: 当て方ごとに、「何も無い」と読めた数（保った数）。棒の組 = 学びの条件、色 = 出した文の組。
右 1 枚: 学びに入れていない、状態の有る言い換え 12 文の読み（当たり / 保ってしまった / 取り違えた）。

python tools/fig_i49zzzr_compare.py [--numbers docs/numbers/i49zzzr_neutral.json] [--out docs/images/i49zzzr_compare.png]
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
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzr_neutral.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzr_compare.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run136_言い方の違う2組"]
    cmp_ = d["比べ"]
    methods = list(cmp_)
    conds = list(cmp_[methods[0]])
    sets = list(cmp_[methods[0]][conds[0]]["状態を変えない文"])
    cols = {sets[0]: "#5b4a8a", sets[1]: "#3f8f7a"}
    fig, axes = plt.subplots(1, 3, figsize=(14.2, 4.8))
    for ax, m in zip(axes[:2], methods):
        for i, c in enumerate(conds):
            for j, s in enumerate(sets):
                r = cmp_[m][c]["状態を変えない文"][s]
                x = i + (j - 0.5) * 0.36
                ax.bar(x, r["保った"], 0.34, color=cols[s], label=f"出した文: {s}" if i == 0 else None)
                ax.text(x, r["保った"] + 0.2, str(r["保った"]), ha="center", fontsize=9)
        ax.axhline(12, color="gray", lw=0.8, ls=":")
        ax.set_xticks(range(len(conds)))
        ax.set_xticklabels([c.replace("を足す", "\nを足す") for c in conds], fontsize=8.5)
        ax.set_ylim(0, 15.5)
        ax.set_yticks(range(0, 13, 3))
        ax.set_title(f"当て方: {m}", fontsize=10)
    axes[0].set_ylabel("「何も無い」と読めた文（各 12 文中）")
    axes[0].legend(fontsize=8.5, frameon=False, loc="upper left")
    ax = axes[2]
    parts = (("当たり", "#4a7aa8"), ("保ってしまった", "#c0504d"), ("取り違えた", "#bdbdbd"))
    xs, labels = [], []
    for k, m in enumerate(methods):
        for i, c in enumerate(conds):
            x = k * (len(conds) + 0.7) + i
            r, bottom = cmp_[m][c]["状態の有る文"], 0
            for nm, col in parts:
                ax.bar(x, r[nm], 0.7, bottom=bottom, color=col, label=nm if k == 0 and i == 0 else None)
                if r[nm]:
                    ax.text(x, bottom + r[nm] / 2, str(r[nm]), ha="center", va="center", fontsize=9, color="white" if nm != "取り違えた" else "black")
                bottom += r[nm]
            xs.append(x)
            labels.append(("元の例\nだけ", "相づち等\nを足す", "雑談\nを足す")[i] if len(conds) == 3 else c)
        ax.text(k * (len(conds) + 0.7) + (len(conds) - 1) / 2, 12.5, m, ha="center", fontsize=9)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylim(0, 15.5)
    ax.set_yticks(range(0, 13, 3))
    ax.set_title("状態の有る言い換え 12 文の読み（学びには入れない）", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper center", ncol=3)
    fig.suptitle("状態を変えない文を学びに足す: 言い方の違う 2 組で比べる（題材を 1 つ抜く、各回 10 文、run136）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
