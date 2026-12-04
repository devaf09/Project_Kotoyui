"""I49zzzzz P0-B の続きの図（掲示板 #262、固定点 #263）: 見つけた行の前後を読む取得集合と、同じ数の平らな上位の行。

python tools/fig_i49zzzzz_p0b16.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b16.png]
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
KEY = "P0-B_見つけた行の前後を読む（#262）"
ROLE = {"05": "操作", "06": "効果", "07": "割れの説明"}
GOT, MAYBE, NONE, ROLEC = "#5b4a8a", "#c8c2d6", "#f2f2f2", "#c9a04a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b16.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    ids = [f"{i:02d}" for i in range(1, 17)]
    lines = []
    for col, x in res["結果"].items():
        name = col.split(" ")[1]
        lines.append((f"{name}・起点 {'・'.join(x['起点'])} の前後 1 行", set(x["和集合"]["取得集合"]), set()))
        c = x["対照"]
        lines.append((f"{name}・平らな上位 {x['和集合']['読んだ行の数']} 行（対照）", set(c["確実に入る行"]) | (set(c["境目の同点の行"]) if c["境目の同点の件数"] == c["境目から入る数"] else set()),
                      set(c["境目の同点の行"]) if c["境目の同点の件数"] > c["境目から入る数"] else set()))
    up = res["上限診断"]
    lines.append((f"上限診断・根拠の行 {up['起点']} を知って起点（別欄）", set(up["取得集合"]), set()))
    fig, ax = plt.subplots(figsize=(13, 4.6))
    n = len(lines)
    for y, (label, got, maybe) in enumerate(lines):
        yy = n - y - 1
        for x, i in enumerate(ids):
            c = GOT if i in got else (MAYBE if i in maybe else NONE)
            ax.add_patch(plt.Rectangle((x, yy), 0.92, 0.85, color=c))
            if i in got or i in maybe:
                ax.text(x + 0.46, yy + 0.42, i, ha="center", va="center", fontsize=8, color="white" if i in got else "black")
        ok = [ROLE[k] for k in ROLE if k in got]
        ax.text(-0.3, yy + 0.42, label, ha="right", va="center", fontsize=8.5)
        ax.text(16.3, yy + 0.42, "入った根拠: " + ("・".join(ok) if ok else "無し") + ("（同点の行は入るか未定）" if maybe else ""), va="center", fontsize=8.5)
    for x, i in enumerate(ids):
        ax.text(x + 0.46, n + 0.1, i + ("\n" + ROLE[i] if i in ROLE else ""), ha="center", va="bottom", fontsize=7.5, color=ROLEC if i in ROLE else "black")
    ax.set_xlim(-9, 24)
    ax.set_ylim(-0.2, n + 1.0)
    ax.axis("off")
    ax.set_title("見つけた行の前後を読むと、用途の根拠は届くか（紫 = 読んだ行、薄紫 = 境目の同点で入るか未定）。条件を見た後の追試", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
