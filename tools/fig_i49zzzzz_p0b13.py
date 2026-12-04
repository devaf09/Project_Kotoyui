"""I49zzzzz P0-B の続きの図（掲示板 #249、固定点 #251）: 名詞の版と「それ」の版で、再読（第 2 回）の点と根拠の行 05 の順位。

python tools/fig_i49zzzzz_p0b13.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b13.png]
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
KEY = "P0-B_名詞の版とそれの版で根拠を拾う（#249）"
PROOF, OTHER, ASKED = "#5b4a8a", "#c8c2d6", "#d9d9d9"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b13.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    qa, qb = res["問い"]["二行"], res["問い"]["一行"]
    fig, axes = plt.subplots(2, 2, figsize=(14, 7.6))
    for r, vn in enumerate(qa["版"]):
        for c, col in enumerate(res["検索器"]):
            x = qa["版"][vn][col]
            st = x["第2回"][0]
            ids = sorted(x["第1回"]["点"])
            vals = [st["点"].get(i, 0.0) for i in ids]
            colors = [ASKED if i == st["問いにした行"] else (PROOF if i in qa["根拠"] else OTHER) for i in ids]
            ax = axes[r][c]
            ax.bar(range(len(ids)), vals, color=colors, edgecolor=["#b5443a" if i in st["首位"] else "none" for i in ids], linewidth=2)
            ax.set_xticks(range(len(ids)))
            ax.set_xticklabels(ids, fontsize=8)
            ax.set_ylim(min(0.0, min(vals) * 1.2), max(vals) * 1.6)
            ax.text(ids.index(st["問いにした行"]), 0, "問い", ha="center", va="bottom", fontsize=8)
            rng = st["根拠の順位の範囲"]["05"]
            rk = f"{rng[0]} 位" if rng[0] == rng[1] else f"{rng[0]}〜{rng[1]} 位"
            ax.set_title(f"問い A・{vn}・{col.split(' ')[1]}  第 2 回（行 {st['問いにした行']} の本文で残り 15 行）  首位 {'・'.join(st['首位'])}、根拠 05 は {rk}", fontsize=9.5)
            y = qb["版"][vn][col]
            ax.text(0.99, 0.97, f"問い A: 二段 {'・'.join(x['二段']['返した行'])}、失敗の段 = {x['失敗の段']}（走査 {x['二段']['走査した行の数']} 行）\n"
                                f"問い A: 平らな上位 2 行 {'・'.join(x['元の問いの上位2行']['返した行'])}（05 が欠けた）\n"
                                f"問い B: 二段 {'・'.join(y['二段']['返した行'])}（余分 {'・'.join(y['二段']['余分な行'])}）",
                    transform=ax.transAxes, ha="right", va="top", fontsize=8.5, bbox=dict(facecolor="white", edgecolor="#999999"))
    fig.suptitle("名詞で呼ぶ版と「それ」で呼ぶ版（紫 = 根拠の行、赤枠 = 首位）。問い A は 4 通りとも第 1 回が 06、第 2 回が 08 で、根拠 05 に届かなかった\n"
                 "16 行の場面 1 つの開発用診断。書き手は検索器の作りを知っている", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
