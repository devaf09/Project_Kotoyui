"""I49zzzzz P0-B の続きの図（掲示板 #271、固定点 #272）: 似て非なる答えの対で、8 つの札が返した行。

python tools/fig_i49zzzzz_p0b19.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b19.png]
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
KEY = "P0-B_似て非なる答えの対（#271）"
ROLE = {"01": "物の名", "02": "困り事", "04": "物の名", "05": "操作", "06": "結果"}
GOT, MAYBE, NONE, ROLEC = "#5b4a8a", "#c8c2d6", "#f2f2f2", "#c9a04a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b19.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    ids = [f"{i:02d}" for i in range(1, 11)]
    tags = sorted(N["札"], key=int)
    fig, ax = plt.subplots(figsize=(11, 5.2))
    n = len(tags)
    for y, t in enumerate(tags):
        v, q, col = N["札"][t]
        x = N["結果"]["版"][v][q][col]
        got, maybe = set(x["確実に入る行"]), set(x["入り得る行"])
        yy = n - y - 1
        for k, i in enumerate(ids):
            c = GOT if i in got else (MAYBE if i in maybe else NONE)
            ax.add_patch(plt.Rectangle((k, yy), 0.92, 0.85, color=c))
            if i in got or i in maybe:
                ax.text(k + 0.46, yy + 0.42, i, ha="center", va="center", fontsize=8, color="white" if i in got else "black")
        ax.text(-0.3, yy + 0.42, f"札{t}  {v}・{q}（{col.split(' ')[1]}）", ha="right", va="center", fontsize=8.5)
        need = "05" if q == "目的" else "06"
        ax.text(10.3, yy + 0.42, f"根拠 {need}: " + ("入る" if need in got else "無し"), va="center", fontsize=8.5)
    for k, i in enumerate(ids):
        ax.text(k + 0.46, n + 0.1, i + ("\n" + ROLE[i] if i in ROLE else ""), ha="center", va="bottom", fontsize=7.5, color=ROLEC if i in ROLE else "black")
    ax.set_xlim(-6.5, 13.5)
    ax.set_ylim(-0.2, n + 1.1)
    ax.axis("off")
    ax.set_title("似て非なる答えの対: どの札も結果の行 06 を返さず、両版で返った行は同じ（紫 = 平らな上位 3 行、同点なし。06 だけが版で違う）", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
