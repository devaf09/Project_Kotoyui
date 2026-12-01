"""I49zzzx の図: 1 冊の本の行で、人が付けた場面の切れ目を拾えるか（run143）。

左: 切れ目と途中を分けられる割合（半々 = .5）。読み方ごと、窓の幅ごと。
右: 近さの低い位置を切れ目の数だけ選んだ時の当たり（前後 1 行を許す）。点線 = でたらめの見込み。

python tools/fig_i49zzzx_book_cuts.py [--numbers docs/numbers/i49zzzx_book_cuts.json] [--out docs/images/i49zzzx_book_cuts.png]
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
KEY = "run143_本の行で人が付けた切れ目を拾う"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzx_book_cuts.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzx_book_cuts.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    rs = d["切れ目を選ぶ"]
    reads = list(dict.fromkeys(r["読み方"] for r in rs))
    widths = sorted({r["幅"] for r in rs})
    by = {(r["読み方"], r["幅"]): r for r in rs}
    cols = ["#c9c1e3", "#7d6fb0", "#3b2f63"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.4, 4.9))
    for i, r in enumerate(reads):
        for j, w in enumerate(widths):
            x = i + (j - 1) * 0.27
            v = by[(r, w)]["分けられる割合"]
            ax.bar(x, v, 0.25, color=cols[j], label=f"窓の幅 {w} 行" if i == 0 else None)
            ax.text(x, v + 0.012, f"{v:.2f}".lstrip("0"), ha="center", fontsize=8)
            h = by[(r, w)]["許す幅ごと"]["1"]
            bx.bar(x, h["当たり"], 0.25, color=cols[j], label=f"窓の幅 {w} 行" if i == 0 else None)
            bx.text(x, h["当たり"] + 0.12, str(h["当たり"]), ha="center", fontsize=8.5)
    ax.axhline(0.5, color="gray", lw=0.8, ls=":")
    ax.set_ylim(0, 1)
    ax.set_ylabel("切れ目と途中を分けられる割合")
    ax.set_title("分けられる割合（点線 = 半々）", fontsize=10)
    chance = max(by[(reads[0], w)]["許す幅ごと"]["1"]["でたらめの見込み"] for w in widths)
    bx.axhline(chance, color="gray", lw=0.8, ls=":")
    bx.text(len(reads) - 0.55, chance + 0.15, f"でたらめの見込み 約 {chance:.1f}", ha="right", fontsize=8.5, color="gray")
    bx.set_ylim(0, 18)
    bx.set_yticks(range(0, 19, 3))
    bx.set_ylabel("当たった切れ目（17〜18 件中）")
    bx.set_title("切れ目の数だけ選んだ時の当たり（前後 1 行を許す）", fontsize=10)
    for x_ in (ax, bx):
        x_.set_xticks(range(len(reads)))
        x_.set_xticklabels([r.replace("属性を入れ替えた", "属性を\n入れ替えた").replace("見出し語 + 属性", "見出し語\n+ 属性") for r in reads], fontsize=8.5)
        x_.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=3)
    fig.suptitle(f"1 冊（{d['行']} 行）で、人が付けた場面の切れ目 {d['本文中の切れ目']} 件を、前後の窓の近さで拾えるか（run143）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
