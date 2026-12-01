"""I49zzzu 段 2 の図: 本物の 5 冊で、場面の鍵を直前の数行から作った時（run126）。左 = 同じ章と別の章を分けられる割合、右 = 結んで引いた時の一位の割合。

python tools/fig_i49zzzu_real.py [--numbers docs/numbers/i49zzzu.json] [--out docs/images/i49zzzu_real.png]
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
LINES = (("場面無し（平らな検索）", "#9a9a9a", "-", "o"), ("正解の章の中だけ（上の限り）", "#4878a8", "-", "o"), ("同じ行の場面の鍵（上の限り）", "#5b4a8a", "-", "o"),
         ("同じ章の離れた所の鍵", "#5b4a8a", "--", "s"), ("別の章の鍵", "#c0504d", "--", "x"), ("問いの文から作った鍵", "#c0504d", ":", "^"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzu.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzu_real.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run126_本物の行"]
    cs = [r["直前の行の数"] for r in d["鍵どうしの近さ"]]
    xs = list(range(len(cs)))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.8))
    sep = lambda key: [r["同じ章と別の章を分けられる割合"][key] for r in d["鍵どうしの近さ"]]
    ax.plot(xs, sep("数え"), marker="o", color="#4878a8", label="数え・全体")
    ax.plot(xs, sep("波"), marker="o", color="#5b4a8a", label="波・全体")
    ax.plot(xs, sep("数え_同じ本の中だけ"), marker="o", mfc="white", ls="--", color="#4878a8", label="数え・同じ本の中だけ")
    ax.plot(xs, sep("波_同じ本の中だけ"), marker="o", mfc="white", ls="--", color="#5b4a8a", label="波・同じ本の中だけ")
    ax.axhline(0.5, color="gray", lw=0.8, ls=":")
    ax.set_ylim(0.3, 1.0)
    ax.set_ylabel("割合")
    ax.set_title("同じ章の鍵と、別の章の鍵を分けられる割合（半々 = .5）", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    for nm, col, ls, mk in LINES:
        bx.plot(xs, [r["結果"][nm]["一位"] for r in d["結んで引く"]], marker=mk, color=col, ls=ls, label=nm)
    bx.set_ylim(-0.03, 1.03)
    bx.set_title("行の鍵 × 場面の鍵 で入れて引く（一位の割合）", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
    for z in (ax, bx):
        z.set_xticks(xs)
        z.set_xticklabels([str(c) for c in cs])
        z.set_xlabel("場面の鍵を作る、直前の行の数")
    fig.suptitle("状況波を本物の 5 冊で（場面 = 章、1024 次元、run126）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
