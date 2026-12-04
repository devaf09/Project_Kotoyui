"""I49zzzzz P0-B の続きの図（掲示板 #239、固定点 #243）: 自然な場面で、根拠の行が全部そろうまでに読む行の数の表。

python tools/fig_i49zzzzz_p0b11.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b11.png]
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
KEY = "P0-B_自然な場面で2行の根拠を拾う（#239）"
GOOD, BAD = "#5b4a8a", "#b5443a"
QNAME = {"二行": "2 行をたどる問い\n（根拠 08・09）", "一行": "1 行の対照\n（根拠 06）"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b11.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["問い"]
    lines = [(q, v, k) for q in res for v in res[q]["版"] for k in ("数え", "行の鍵の和")]
    heads = ["平らな検索\n（16 行）", "親で 1 束だけ残す\n（8 行）", "親で 2 束残す\n（16 行 = 全部）"]
    fig, ax = plt.subplots(figsize=(13, 6.4))
    n = len(lines)
    for y, (q, v, k) in enumerate(lines):
        x = res[q]["版"][v][k]
        cells = [x["平ら"], x["残す束ごと"]["1"], x["残す束ごと"]["2"]]
        ax.text(-0.05, n - y - 0.5, f"{QNAME[q] if (y % 4 == 0) else ''}", ha="right", va="center", fontsize=9.5)
        ax.text(0.95, n - y - 0.5, f"{v}・{k}\n束 0 = {x['束の中身'][0][0]}〜{x['束の中身'][0][-1]}", ha="right", va="center", fontsize=8.5)
        for c, cell in enumerate(cells):
            ok = cell["根拠が全部残った"]
            ax.add_patch(plt.Rectangle((1 + c, n - y - 1), 0.96, 0.9, color=GOOD if ok else BAD, alpha=0.88))
            txt = f"上位 {cell['そろうまでに読む行']} 行でそろう" if ok else "そろわない（探索外 " + "・".join(cell["探索外の根拠"]) + "）"
            ax.text(1.48 + c, n - y - 0.55, f"{txt}\n首位の行 {cell['首位の行']}", ha="center", va="center", color="white", fontsize=9)
    for c, h in enumerate(heads):
        ax.text(1.48 + c, n + 0.3, h, ha="center", va="center", fontsize=10)
    ax.set_xlim(-1.1, 4.05)
    ax.set_ylim(-0.2, n + 0.8)
    ax.axis("off")
    ax.set_title("自然な 16 行の場面: 根拠の行が全部そろうまでに、葉の上位何行を読むか（紫 = そろう、赤 = そろわない）\n同じ場面の 2 版の対照。答えを出せたかは未評価", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
