"""I49zzzv の図: 語板の属性で、問いにだけ有る語から正解の行の語を引く（run127）。左 = 語板に項目が有る割合、右 = 相方が 10 位以内に来た語の割合（比べ役と並べる）。

python tools/fig_i49zzzv.py [--numbers docs/numbers/i49zzzv.json] [--out docs/images/i49zzzv.png]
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
POS = (("全体", None), ("名詞", "NOUN"), ("動詞", "VERB"), ("形容詞", "ADJ"), ("固有名詞", "PROPN"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzv.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzv.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run127_語板の属性で語を引く"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.2, 4.6))
    cov = d["棚の語"]
    get = lambda p, key: (cov["全体"] if p is None else cov["品詞ごと"][p])[key]
    xs = range(len(POS))
    ax.bar([x - 0.2 for x in xs], [get(p, "種類の割合") for _, p in POS], 0.4, color="#9db7d5", label="種類")
    ax.bar([x + 0.2 for x in xs], [get(p, "延べの割合") for _, p in POS], 0.4, color="#4878a8", label="延べ")
    for x, (_, p) in zip(xs, POS):
        ax.text(x - 0.2, get(p, "種類の割合") + 0.01, f"{get(p, '種類の割合'):.2f}", ha="center", fontsize=8)
        ax.text(x + 0.2, get(p, "延べの割合") + 0.01, f"{get(p, '延べの割合'):.2f}", ha="center", fontsize=8)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([n for n, _ in POS])
    ax.set_ylim(0, 1.12)
    ax.set_title(f"棚の語の内、語板に項目が有る割合（{cov['全体']['種類']} 種類）", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=2)
    r = d["語だけで引く"]
    rows = [("そのまま", r["そのまま"], "#5b4a8a"), ("属性を\n入れ替えた", r["属性を入れ替えた"], "#9a9a9a")] + [(f"正解を {s['ずらし']} 問\nずらした", s, "#c9c9c9") for s in r["正解をずらした"]]
    for i, (nm, s, col) in enumerate(rows):
        v = s["分け"]["相方が上に来る"] / s["問いにだけ有る語"]
        bx.bar(i, v, 0.6, color=col)
        bx.text(i, v + 0.004, f"{s['分け']['相方が上に来る']} / {s['問いにだけ有る語']} 語\n{s['相方が上に来る語を持つ問い']} / {s['問いの数']} 問", ha="center", fontsize=8)
    bx.set_xticks(range(len(rows)))
    bx.set_xticklabels([nm for nm, _, _ in rows], fontsize=8.5)
    bx.set_ylim(0, 0.2)
    bx.set_ylabel("割合")
    bx.set_title(f"問いにだけ有る語の内、正解の行の語が {r['そのまま']['k']} 位以内に来た割合\n（棚の語 {r['そのまま']['棚の語の数']} 個の中で）", fontsize=9.5)
    fig.suptitle("意味の入口を語板の属性で確かめる（語だけ。5 冊と、意味だけ近い問い 30 問、run127）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
