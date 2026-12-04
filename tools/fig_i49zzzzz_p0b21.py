"""I49zzzzz P0-B の続きの図（掲示板 #281、固定点 #282）: 合成課題で、未知の事例 A・B に対する過去の事例 甲・乙 の点と、受け渡しの採点。

python tools/fig_i49zzzzz_p0b21.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b21.png]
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
KEY = "P0-B_事例の選択と結果の受け渡し（#281）"
LAB = {"甲": "甲（同じ物を二度）", "乙": "乙（別の物を一度ずつ）"}
COL = {"甲": "#5b4a8a", "乙": "#c9a04a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b21.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    res, right = N["結果"], N["正しい過去の事例"]
    us = list(res["検索"])
    cols = list(res["検索"][us[0]])
    w1 = list(res["世界"])[0]
    fig, axes = plt.subplots(1, len(cols), figsize=(11, 4.8))
    for ax, col in zip(axes, cols):
        top = 0.0
        for k, u in enumerate(us):
            e = res["検索"][u][col]["事例"]
            for j, c in enumerate(("甲", "乙")):
                x = k * 3 + j
                ax.bar(x, e[c]["点"], color=COL[c], width=0.85, label=LAB[c] if k == 0 else None)
                top = max(top, e[c]["点"])
                ax.text(x, e[c]["点"], f"{e[c]['順位の範囲'][0]} 位" + ("\n（正しい過去）" if right[u] == c else ""), ha="center", va="bottom", fontsize=8.5)
            h = res["世界"][w1][u]["受け渡し"][col]
            ax.text(k * 3 + 0.5, -0.12, f"根拠: {'合う' if h['根拠が合う'] else '外れ'}・印: {'合う' if h['印が合う'] else '外れ'}", ha="center", va="top", fontsize=8.5, transform=ax.get_xaxis_transform())
        ax.set_xticks([0.5, 3.5])
        ax.set_xticklabels([f"未知 {u}" for u in us])
        ax.set_ylim(0, top * 1.4)
        ax.set_title(col, fontsize=10)
        ax.set_ylabel("点")
        ax.legend(fontsize=8, loc="upper left")
    fig.suptitle("A でも B でも乙が 1 位で首位は切り替わらず、A の受け渡しは根拠も印も外れた（検算は全部合い、対照は全部保留）", fontsize=10)
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.17)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
