"""I49zzzt（run125）の図: 意味だけ近い問い（Q17、30 問）で、正解の行の順位と、問いと正解の行の文字 2 つ組の重なり。

python tools/fig_i49zzzt_q17.py [--numbers docs/numbers/i49zzzt.json] [--out docs/images/i49zzzt_q17.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SHOW = (("平ら・文字 2 つ組の数え", "数え", "#3a3a3a", "o"), ("平ら・文字 2 つ組の数え（珍しさの重み）", "数え（珍しさの重み）", "#c0504d", "s"), ("平ら・波・1024 次元", "波 1024 次元", "#4878a8", "^"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzt.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzt_q17.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run125_研究担当の問い"]
    q, n = d["Q17"], d["行の合計"]
    fig, ax = plt.subplots(figsize=(8.4, 4.9))
    for j, (key, lab, c, m) in enumerate(SHOW):
        ax.scatter([r["重なり"] + (j - 1) * 0.0025 for r in q["問いごと"]], [r["順位"][key] for r in q["問いごと"]], color=c, marker=m, s=34, alpha=0.85, label=lab, edgecolors="none")
    ax.axhline(10, color="gray", ls=":", lw=1)
    ax.text(0.152, 9.3, "10 位", fontsize=8, color="gray", ha="center", va="bottom")
    ax.axhline(n, color="gray", ls=":", lw=1)
    ax.text(0.152, n * 0.93, f"一番下（{n:,} 位）", fontsize=8, color="gray", ha="center", va="bottom")
    ax.set_yscale("log")
    ax.invert_yaxis()
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlim(-0.012, 0.205)
    ax.set_xlabel("問いの文字 2 つ組の内、正解の行にも有る割合")
    ax.set_ylabel("正解の行の順位（上ほど良い）")
    ax.set_title(f"意味だけ近い問い {q['問いの数']} 問: 文字の重なりが無いと、どの検索でも引けない", fontsize=10.5)
    ax.legend(fontsize=9, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.45))
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
