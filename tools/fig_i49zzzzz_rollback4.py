"""I49zzzzz 段 9 の続きの図（掲示板 #194 の (a)、固定点 #195）: 開発列 Z を全部に通した結果と、出典の入れ替え。

python tools/fig_i49zzzzz_rollback4.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback4.png]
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
KEY = "段9_開発列 Z を全部に通す（#194 a）"
CELLS = (("訂正前の解釈", "#5b4a8a"), ("訂正の解釈", "#b5443a"), ("保留（現在値 0）", "#9a9a9a"), ("確定を避けた（競合）", "#c9a04a"))


def _stack(ax, labels, cells, title, fs=7):
    bottom = [0] * len(labels)
    for name, color in CELLS:
        vals = [c[name] for c in cells]
        ax.bar(range(len(labels)), vals, 0.65, bottom=bottom, color=color, label=name)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=fs)
    ax.set_yticks([0, 1, 2])
    ax.set_ylim(0, 2.9)
    ax.set_title(title, fontsize=10)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback4.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 3, figsize=(17, 4.8), gridspec_kw=dict(width_ratios=[1.6, 1.4, 0.9]))
    wrap = lambda k: k.replace("・", "\n").replace("による", "\nによる").replace("への", "\nへの").replace("の似た", "\nの似た")
    short = ("1\n再読", "2\n引用", "3 同じ人\n言い直し", "4 独立\n同じ向き", "5 独立\n訂正前", "6\n別の用件")
    labels = [wrap(k) for k in res["世界"]] + list(short)
    cells = [v["Z"] for v in res["世界"].values()] + [v["Z"] for v in res["入力"].values()]
    _stack(axes[0], labels, cells, "Z: 138 節の 5 世界と、「基本」の後の 6 入力（誤った訂正の記録 2）")
    axes[0].axvline(4.5, color="#333333", lw=0.8)
    axes[0].legend(fontsize=7.5, loc="upper right", ncol=2)
    c2 = res["検査2"]
    labels, cells = [], []
    for k, v in c2.items():
        for col in ("Z", "Z+K"):
            labels.append(f"{k.split(' ')[0]}\n{col}")
            cells.append(v[col]["欄"])
    _stack(axes[1], labels, cells, "反証と食い違う観察が来た時（140 節の 5 入力、Z と Z+K）", fs=8)
    ax = axes[2]
    sw = res["入れ替え"]
    cols = [k for k in sw if k != "入れ替えた後報"]
    for j, (key, color) in enumerate((("対象側に残った誤った訂正", "#b5443a"), ("無関係側で壊れた正しい訂正", "#3f8f8a"))):
        vals = [sw[c][key] for c in cols]
        xs = [i + (j - 0.5) * 0.36 for i in range(len(cols))]
        ax.bar(xs, vals, 0.34, color=color, label=key)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.04, str(v), ha="center", fontsize=8)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([c.replace("・", "\n") for c in cols], fontsize=7.5)
    ax.set_yticks([0, 1, 2])
    ax.set_ylim(0, 2.9)
    ax.set_title("出典を意図的に入れ替えた時（各 2 件中）", fontsize=10)
    ax.legend(fontsize=7.5, loc="upper left")
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("開発列 Z（寄与 0・出典を残す・現在の点差）を全部に通す（掲示板 #194 a、固定点 #195。作り物、一度だけ数えた）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
