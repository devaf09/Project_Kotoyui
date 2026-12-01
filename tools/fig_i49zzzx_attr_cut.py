"""I49zzzx の図: 人の話し合いの場面の切れ目を、語板の属性で直前と直後の窓を比べて拾えるか（run140）。

左: 切れ目と途中を分けられる割合（半々 = .5）。読み方 5 つ × 窓の幅 3 つ。◇ = 同じ対話・同じ「話し手が替わったか」の中だけで比べた割合。
右: 「先を予測する」二択の対（履歴 3・候補 3・先読み 0）に同じ読み方を当てた時の、問いごとの当たり。× = 確かめの世界。

python tools/fig_i49zzzx_attr_cut.py [--numbers docs/numbers/i49zzzx_attr_cut.json] [--out docs/images/i49zzzx_attr_cut.png]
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
READS = ("文字の数え", "見出し語", "属性", "属性を入れ替えた", "見出し語 + 属性")
COLS = ("#9a9a9a", "#4878a8", "#5b4a8a", "#c9c2de", "#3f8f7a")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzx_attr_cut.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzx_attr_cut.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run140_属性で切れ目を拾う"]
    by = {(r["読み方"], r["幅"]): r for r in d["切れ目"]}
    widths = sorted({r["幅"] for r in d["切れ目"]})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 4.9))
    for j, r in enumerate(READS):
        for i, w in enumerate(widths):
            m = by[(r, w)]
            x = i + (j - 2) * 0.17
            ax.bar(x, m["分けられる割合"], 0.16, color=COLS[j], label=r if i == 0 else None)
            ax.text(x, max(m["分けられる割合"], m["同じ対話・同じ話し手の交代の中で"]) + 0.018, f"{m['分けられる割合']:.2f}"[1:], ha="center", fontsize=7.5)
            ax.plot([x], [m["同じ対話・同じ話し手の交代の中で"]], marker="D", color="black", ms=3.5, ls="none", label="同じ対話・同じ話し手の交代の中で比べた割合" if i == 0 and j == 0 else None)
    ax.axhline(0.5, color="black", lw=0.9, ls="--")
    ax.set_xticks(range(len(widths)))
    ax.set_xticklabels([f"前後 {w} 発話" for w in widths])
    ax.set_ylim(0.3, 0.86)
    ax.set_ylabel("切れ目と途中を分けられる割合")
    ax.set_title(f"場面の切れ目（{by[(READS[0], widths[0])]['切れ目']}）と途中（{by[(READS[0], widths[0])]['途中']}）", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="upper left", ncol=2)
    row = d["先を予測する二択"][0]
    kinds = ("同じ話題の続き", "切れ目のすぐ後", "別の話題へ")
    for j, r in enumerate(READS):
        for i, k in enumerate(kinds):
            m = row["種類ごと"][k]["読み方"][r]
            x = i + (j - 2) * 0.17
            bx.bar(x, m["問いごとの当たり"], 0.16, color=COLS[j], yerr=m["揺れ"], ecolor="#555555", capsize=1.5)
            bx.text(x, m["問いごとの当たり"] + m["揺れ"] + 0.012, f"{m['問いごとの当たり']:.2f}"[1:], ha="center", fontsize=7.5)
            bx.plot([x], [m["確かめの世界"]], marker="x", color="black", ms=4.5, ls="none", label="確かめの世界" if i == 0 and j == 0 else None)
    bx.axhline(0.5, color="black", lw=0.9, ls="--")
    bx.set_xticks(range(len(kinds)))
    bx.set_xticklabels([f"{k}\n（{row['種類ごと'][k]['対']} 対）" for k in kinds], fontsize=9)
    bx.set_ylim(0.3, 0.86)
    bx.set_title(f"「先を予測する」二択（履歴 {row['履歴の幅']}・候補 {row['候補の幅']}・先読み {row['先読みの距離']}）: 問いごとの当たり", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="upper right")
    fig.suptitle("人の話し合いの場面の切れ目を、語板の属性で前後の窓を比べて拾えるか（Kyutech 2015DM、9 対話、run140）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
