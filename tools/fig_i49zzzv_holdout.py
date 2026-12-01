"""I49zzzv の図: run128b で選んだ条件を、まだ使っていない 30 問にそのまま当てた時（run137）。

左: 10 位以内の問いの数を、条件を選ぶのに使った 30 問（run128b）と、未見の 30 問（run137）で並べる。
中: 未見の 30 問の 100 位以内の数（属性だけ・入れ替えた属性だけ も並べる）。
右: 問いごとの順位（横 = 文字だけ、縦 = 文字 + 属性）。文字が 1 つも重ならない問いは別の印。

python tools/fig_i49zzzv_holdout.py [--numbers docs/numbers/i49zzzv.json] [--out docs/images/i49zzzv_holdout.png]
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
CHARS = "文字 2 つ組の数え（珍しさの重み）"
FIXED = "文字 + 属性・全部の語・珍しさ"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzv.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzv_holdout.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    allnum = json.load(open(a.numbers, encoding="utf-8"))
    dev, new = allnum["run128b_行の検索に入れる"], allnum["run137_未見の30問"]
    bd, bn = {m["検索"]: m for m in dev["検索"]}, {m["検索"]: m for m in new["検索"]}
    rows = [("文字だけ", CHARS), ("文字 +\n見出し語", "文字 + 見出し語・珍しさ"), ("文字 + 属性\n（選んだ条件）", FIXED), ("文字 + 属性を\n入れ替えた", "文字 + 属性を入れ替えた・全部の語・珍しさ")]
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(15.0, 4.9), gridspec_kw=dict(width_ratios=[1.25, 1.5, 1.05]))
    for j, (src, col, lab) in enumerate(((bd, "#b9aed6", "選ぶのに使った 30 問（run128b）"), (bn, "#5b4a8a", "未見の 30 問（run137）"))):
        for i, (_, nm) in enumerate(rows):
            v = src[nm]["全体"]["十位以内"]
            x = i + (j - 0.5) * 0.38
            ax.bar(x, v, 0.36, color=col, label=lab if i == 0 else None)
            ax.text(x, v + 0.25, str(v), ha="center", fontsize=9)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([r[0] for r in rows], fontsize=8.5)
    ax.set_ylim(0, 17)
    ax.set_ylabel("正解の行が 10 位以内の問い（30 問中）")
    ax.set_title("10 位以内", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    rows2 = rows + [("属性だけ", "属性・全部の語・珍しさ"), ("入れ替えた\n属性だけ", "属性を入れ替えた・全部の語・珍しさ")]
    for i, (_, nm) in enumerate(rows2):
        for j, (part, col, lab) in enumerate((("重なりが多い側", "#4878a8", "文字の重なりが多い側（15 問）"), ("重なりが少ない側", "#e0a34a", "少ない側（15 問）"))):
            v = bn[nm][part]["百位以内"]
            x = i + (j - 0.5) * 0.38
            bx.bar(x, v, 0.36, color=col, label=lab if i == 0 else None)
            bx.text(x, v + 0.2, str(v), ha="center", fontsize=9)
    bx.set_xticks(range(len(rows2)))
    bx.set_xticklabels([r[0] for r in rows2], fontsize=8)
    bx.set_ylim(0, 15)
    bx.set_title("未見の 30 問: 100 位以内（重なりで 2 つに分ける）", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="upper right")
    qs = new["問いごと"]
    for zero, col, mk, lab in ((False, "#4878a8", "o", "文字が少しでも重なる問い"), (True, "#c0504d", "x", "文字が 1 つも重ならない問い")):
        pts = [(q["順位"][CHARS], q["順位"][FIXED]) for q in qs if (q["重なり"] == 0) == zero]
        cx.scatter([p[0] for p in pts], [p[1] for p in pts], c=col, marker=mk, s=34, label=f"{lab}（{len(pts)}）")
    lim = (0.8, new["行の合計"] * 1.3)
    cx.plot(lim, lim, color="gray", lw=0.8, ls=":")
    for v in (10, 100):
        cx.axhline(v, color="gray", lw=0.5, ls="--")
        cx.axvline(v, color="gray", lw=0.5, ls="--")
    cx.set_xscale("log")
    cx.set_yscale("log")
    cx.set_xlim(*lim)
    cx.set_ylim(*lim)
    cx.set_xlabel("文字だけの順位")
    cx.set_ylabel("文字 + 属性（選んだ条件）の順位")
    cx.set_title("未見の 30 問: 問いごとの順位（線より下が良く成った問い）", fontsize=9.5)
    cx.legend(fontsize=8, frameon=False, loc="upper left")
    fig.suptitle("選んだ条件を、まだ使っていない 30 問にそのまま当てる（5 冊 2,722 行、run137）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
