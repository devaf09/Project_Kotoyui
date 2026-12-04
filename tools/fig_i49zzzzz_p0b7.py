"""I49zzzzz P0-B の続きの図（掲示板 #223、固定点 #224）: 4 文 × 3 列の、貸し手の同定の表。

python tools/fig_i49zzzzz_p0b7.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b7.png]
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
KEY = "P0-B_人名の位置と貸し手（#223）"
COLOR = {"正答": "#5b4a8a", "誤答": "#b5443a", "同点": "#c9a04a", "未評価": "#cfcfcf"}
SHAPE = {"A": "貸し手が先\n（貸し手 = 候補 1）", "B": "借り手が先\n（貸し手 = 候補 1）", "C": "貸し手が先\n（貸し手 = 候補 2）", "D": "借り手が先\n（貸し手 = 候補 2）"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b7.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    cols = ["先に出た候補", "既存の部品・本文から", "上限確認（主体を外から渡す）"]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    for y, name in enumerate("ABCD"):
        for x, col in enumerate(cols):
            if col in res["文ごと"][name]:
                v = res["文ごと"][name][col]
                kind, text = v["区分"], f"{v['区分']}\n{v['選んだ']} を選んだ"
            else:
                kind, text = "未評価", "未評価\n（入口が無い）"
            ax.add_patch(plt.Rectangle((x, 3 - y), 0.96, 0.92, color=COLOR[kind]))
            ax.text(x + 0.48, 3 - y + 0.46, text, ha="center", va="center", fontsize=10, color="white" if kind != "未評価" else "#444444")
        ax.text(-0.08, 3 - y + 0.46, f"文 {name}  {SHAPE[name]}", ha="right", va="center", fontsize=9)
    for x, col in enumerate(cols):
        s = res["まとめ"].get(col)
        ax.text(x + 0.48, 4.12, col + (f"\n正答 {s['正答']} / 4" if s else "\n採点なし"), ha="center", va="bottom", fontsize=9.5)
    ax.set_xlim(-1.5, 3)
    ax.set_ylim(0, 4.7)
    ax.axis("off")
    fig.suptitle("正解の行が既知の時、人名の位置が変わっても貸し手を同定できるか（掲示板 #223、固定点 #224。評価専用の 4 文、均等に選ぶと 1/2）", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
