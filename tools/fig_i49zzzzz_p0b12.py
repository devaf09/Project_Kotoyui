"""I49zzzzz P0-B の続きの図（掲示板 #246、固定点 #247）: 最初に見つけた行から、離れた根拠へ戻る二段の検索の点。

python tools/fig_i49zzzzz_p0b12.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b12.png]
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
KEY = "P0-B_最初の行から離れた根拠へ戻る（#246）"
PROOF, OTHER, ASKED = "#5b4a8a", "#c8c2d6", "#d9d9d9"
QNAME = {"二行": "問い A（根拠 08・09）", "一行": "問い B（根拠 06）"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b12.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    cols = res["検索器"]
    fig, axes = plt.subplots(4, 2, figsize=(14, 11.5))
    for r, (q, qv) in enumerate(res["問い"].items()):
        for c, col in enumerate(cols):
            x = qv["版"]["またぐ版"][col]
            ids = sorted(x["第1回"]["点"])
            for k, (stage, sc, asked) in enumerate((("第 1 回: 問いで 16 行", x["第1回"]["点"], None),
                                                    (f"第 2 回: 行 {x['第2回'][0]['問いにした行']} の本文で残り 15 行", x["第2回"][0]["点"], x["第2回"][0]["問いにした行"]))):
                ax = axes[2 * r + k][c]
                tops = x["第1回"]["首位"] if k == 0 else x["第2回"][0]["首位"]
                vals = [sc.get(i, 0.0) for i in ids]
                colors = [ASKED if i == asked else (PROOF if i in qv["根拠"] else OTHER) for i in ids]
                ax.bar(range(len(ids)), vals, color=colors, edgecolor=["#b5443a" if i in tops else "none" for i in ids], linewidth=2)
                ax.set_ylim(min(0.0, min(vals) * 1.2), max(vals) * (1.7 if k == 1 else 1.1))
                ax.set_xticks(range(len(ids)))
                ax.set_xticklabels(ids, fontsize=8)
                ax.set_title(f"{QNAME[q]}・{col.split(' ')[1]}  {stage}  首位 {'・'.join(tops)}", fontsize=9.5)
                if asked:
                    ax.text(ids.index(asked), 0, "問い", ha="center", va="bottom", fontsize=8)
            last = axes[2 * r + 1][c]
            two, top2 = x["二段"], x["元の問いの上位2行"]
            last.text(0.99, 0.97, f"二段で返した行 {'・'.join(two['返した行'])}（余分 {len(two['余分な行'])}、走査 {two['走査した行の数']} 行）\n元の問いの上位 2 行 {'・'.join(top2['返した行'])}（余分 {len(top2['余分な行'])}、走査 {top2['走査した行の数']} 行）",
                      transform=last.transAxes, ha="right", va="top", fontsize=8.5, bbox=dict(facecolor="white", edgecolor="#999999"))
    fig.suptitle("最初に見つけた行から、離れた根拠へ戻る二段の検索（紫 = 根拠の行、赤枠 = 首位）。16 行の場面 1 つの開発用診断。2 版の結果は同じ", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
