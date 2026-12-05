"""I49zzzzz P0-B の続きの図（掲示板 #346、固定点 #347）: 呼び掛けの位置だけを替えた 2 版で、板が選んだ名前と絞り。

python tools/fig_i49zzzzz_p0b32.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b32.png]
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
KEY = "P0-B_呼び掛けの位置だけを替えた 2 版（#346）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b32.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    R = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    vs = list(R["版"])
    boards = list(R["版"][vs[0]]["板"])
    cols = ["宛先の位置"] + boards
    cells = []
    for v in vs:
        x = R["版"][v]
        row = ["(" + "・".join(map(str, x["位置"]["最終発話の話し手の印が出る発話"])) + ")"]
        for b in boards:
            y = x["板"][b]
            row.append(f"{y['選んだ名前']}（{y['絞り']}、({y['問いの発話']})）")
        cells.append(row)
    fig, ax = plt.subplots(figsize=(11, 2.8))
    ax.axis("off")
    tb = ax.table(cellText=cells, rowLabels=vs, colLabels=cols, loc="center", cellLoc="center")
    tb.scale(1, 2.0)
    tb.auto_set_font_size(False)
    tb.set_fontsize(9)
    for (r, c), cell in tb.get_celld().items():
        if r > 0 and c >= 1:
            cell.set_facecolor("#e8e2f4" if r == 1 else "#f4ead2")
    fig.suptitle("呼び掛けを (1) から (2) へ移すだけで、板の 3 版とも選んだ名前が入れ替わった（絞りは両版とも宛先、開いた問いと絞る前の残りは同じ 2 つ）", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
