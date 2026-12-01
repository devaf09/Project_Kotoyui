"""I49zzzv 段 2 の図: 語板の属性を行の検索に入れた時の、正解の行の順位（run128b。Q17 の 30 問）。一位・10 位以内・100 位以内の問いの数を、検索ごとに並べる。

python tools/fig_i49zzzv_lines.py [--numbers docs/numbers/i49zzzv.json] [--out docs/images/i49zzzv_lines.png] [--weight 珍しさ]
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
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzv.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzv_lines.png"))
    ap.add_argument("--weight", default="珍しさ")
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run128b_行の検索に入れる"]
    by = {m["検索"]: m for m in d["検索"]}
    w = a.weight
    rows = [("文字だけ", "文字 2 つ組の数え（珍しさの重み）"), ("文字 +\n見出し語", f"文字 + 見出し語・{w}"), ("文字 +\n属性", f"文字 + 属性・全部の語・{w}"),
            ("文字 + 属性\n（違う語だけ）", f"文字 + 属性・違う語だけ・{w}"), ("文字 + 属性を\n入れ替えた", f"文字 + 属性を入れ替えた・全部の語・{w}")]
    keys = (("一位", "#5b4a8a"), ("十位以内", "#4878a8"), ("百位以内", "#c9d6e6"))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.7), gridspec_kw=dict(width_ratios=[1.6, 1]))
    for z, part, title in ((ax, "全体", f"全部の問い（{d['問いの数']} 問）"), (bx, "重なりが少ない側", "問いと正解の行で、文字がほぼ重ならない側（15 問）")):
        for j, (key, col) in enumerate(keys):
            vals = [by[nm][part][key] for _, nm in rows]
            xs = [i + (j - 1) * 0.27 for i in range(len(rows))]
            z.bar(xs, vals, 0.27, color=col, label={"一位": "一位", "十位以内": "10 位以内", "百位以内": "100 位以内"}[key])
            for x, v in zip(xs, vals):
                z.text(x, v + 0.2, str(v), ha="center", fontsize=8)
        z.set_xticks(range(len(rows)))
        z.set_xticklabels([n.replace("文字 + 属性\n（違う語だけ）", "文字 + 属性\n違う語だけ").replace("文字 + 属性を\n入れ替えた", "文字 + 属性\n入れ替えた") for n, _ in rows], fontsize=8 if z is ax else 7)
        z.set_ylim(0, 21)
        z.set_yticks(range(0, 21, 5))
        z.set_title(title, fontsize=10)
    ax.set_ylabel("問いの数")
    ax.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=3)
    fig.suptitle(f"語板の属性を行の検索に入れると（意味だけ近い問い、5 冊 {d['行の合計']} 行、語の重さ = {w}、run128b）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
