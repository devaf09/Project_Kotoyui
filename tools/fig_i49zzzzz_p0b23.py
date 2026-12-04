"""I49zzzzz P0-B の続きの図（掲示板 #287、固定点 #288）: 同じ算式に、本文の名詞句と人の個体 ID を渡した時の事例内の値。

python tools/fig_i49zzzzz_p0b23.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b23.png]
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
KEY = "P0-B_本文の名詞句をそのまま渡す（#287）"
SER = (("表記の完全一致", "本文の名詞句", "#d9d2e9"), ("表記の完全一致", "個体 ID（166 節）", "#9a9a9a"),
       ("S の鍵の内積", "本文の名詞句", "#c9a04a"), ("S の鍵の内積", "個体 ID（166 節）", "#5b4a8a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b23.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    names = ["過去 甲（同じ物）", "過去 乙（別の物）", "未知 A（同じ物）", "未知 B（別の物）"]
    fig, ax = plt.subplots(figsize=(11, 5.0))
    w = 0.2
    for s, (m, src, c) in enumerate(SER):
        x = N[m][src]
        vals = [x["過去の事例内の値"]["甲"], x["過去の事例内の値"]["乙"], x["未知"]["A"]["事例内の値"], x["未知"]["B"]["事例内の値"]]
        for k, v in enumerate(vals):
            ax.bar(k + (s - 1.5) * w, v, width=w, color=c, label=f"{m}・{src}" if k == 0 else None)
            ax.text(k + (s - 1.5) * w, v + (0.02 if v >= 0 else -0.02), f"{v:.2g}", ha="center", va="bottom" if v >= 0 else "top", fontsize=7)
    for k, u in ((2, "A"), (3, "B")):
        lines = [f"{m[:2]}・{src[:2]}: {N[m][src]['未知'][u]['選んだ過去']}" for m, src, _ in SER]
        ax.text(k, -0.12, "\n".join(lines), ha="center", va="top", fontsize=7.5)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_xticks(range(4))
    ax.set_xticklabels(names)
    ax.set_ylim(-0.55, 1.3)
    ax.set_ylabel("事例内の値")
    ax.legend(fontsize=8, loc="upper right")
    ax.set_title("本文の名詞句を渡すと、完全一致は全部保留、S は A も B も乙（個体 ID なら両方成功）。棒の下 = 選んだ過去", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
