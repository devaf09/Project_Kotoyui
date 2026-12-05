"""I49zzzzz P0-B の続きの図（掲示板 #333、固定点 #334）: 既存の開いている問いの板に会話をそのまま読ませた時の、時点ごとの開いた問いの数と、全部を渡した時の出力。

python tools/fig_i49zzzzz_p0b31.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b31.png]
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
KEY = "P0-B_既存の開いている問いの板に読ませる（#333）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b31.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    R = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    vs = R["版"]
    ts = list(R["結果"][vs[0]]["時点"])
    cols = [f"({t}) まで" for t in ts] + ["(8) を渡した"]
    cells = []
    for v in vs:
        x = R["結果"][v]
        row = [f"開いた問い {len(x['時点'][t]['開いた'])}" for t in ts]
        row.append(x["全部を渡した時"]["対象"])
        cells.append(row)
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.axis("off")
    tb = ax.table(cellText=cells, rowLabels=vs, colLabels=cols, loc="center", cellLoc="center")
    tb.scale(1, 1.8)
    for (r, c), cell in tb.get_celld().items():
        if r > 0 and c >= 0:
            cell.set_facecolor("#eeeeee")
    miss = "・".join(R["不足する入力"])
    fig.suptitle(f"既存の板に名「…」の 8 行をそのまま読ませた: 3 版とも問いが 1 つも開かない。不足する入力 = {miss}", fontsize=10)
    fig.text(0.5, 0.06, f"入力 A（行を繋いだ一本の履歴）は {R['入力A']['発話の数']} 発話に切れ、話し手の印は全部空", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.1, 1, 0.92))
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
