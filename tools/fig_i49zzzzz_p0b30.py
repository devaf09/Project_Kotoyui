"""I49zzzzz P0-B の続きの図（掲示板 #330、固定点 #331）: (8) の本文で引き直した点（本体）と、人が渡した (5) の本文で引き直した点（参考）。

python tools/fig_i49zzzzz_p0b30.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b30.png]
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
KEY = "P0-B_起点の本文で引き直して根拠へ戻る（#330）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b30.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    R = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    N, watch = R["結果"], set(R["見る行"])
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.2))
    for c, (col, x) in enumerate(N.items()):
        for r, (y, name) in enumerate(((x["本体_本文の起点"][0], "本体"), (x["参考_人が渡した起点"], "参考（人が渡した起点）"))):
            ax = axes[r][c]
            ids = sorted(y["点"], key=int)
            cs = ["#5b4a8a" if i in y["首位"] else "#c9a04a" if i in watch else "#cccccc" for i in ids]
            ax.bar(range(len(ids)), [y["点"][i] for i in ids], color=cs)
            ax.axhline(0, color="black", linewidth=0.6)
            ax.set_xticks(range(len(ids)))
            ax.set_xticklabels([f"({i})" for i in ids])
            ax.set_title(f"{col}・{name}: 起点 ({y['起点']}) → 首位 ({'・'.join(y['首位'])})", fontsize=9)
    fig.suptitle("紫 = 引き直しの首位、黄 = 根拠の行 (5)・(2)。(8) からは S・G とも (6) に行き (5) へ戻れず、(5) からは両方 (2) が首位", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
