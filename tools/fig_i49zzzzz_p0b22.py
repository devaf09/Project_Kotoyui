"""I49zzzzz P0-B の続きの図（掲示板 #284、固定点 #285）: 人が個体 ID を注記した時の、事例内の値（① 数値参照・② 記号の鍵）。

python tools/fig_i49zzzzz_p0b22.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b22.png]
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
KEY = "P0-B_照応を外から渡す上限診断（#284）"
SER = (("元の ID", "① 数値参照", "#9a9a9a"), ("元の ID", "② 記号の鍵", "#5b4a8a"), ("置き換えた ID", "② 記号の鍵", "#c9a04a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b22.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    names = ["過去 甲", "過去 乙", "未知 A", "未知 B"]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    w = 0.26
    for s, (ids, m, c) in enumerate(SER):
        x = N[ids][m]
        vals = [x["過去の事例内の値"]["甲"], x["過去の事例内の値"]["乙"], x["未知"]["A"]["事例内の値"], x["未知"]["B"]["事例内の値"]]
        for k, v in enumerate(vals):
            ax.bar(k + (s - 1) * w, v, width=w, color=c, label=f"{m}（{ids}）" if k == 0 else None)
            ax.text(k + (s - 1) * w, v + (0.02 if v >= 0 else -0.02), f"{v:.3g}", ha="center", va="bottom" if v >= 0 else "top", fontsize=7.5)
    for k, u in ((2, "A"), (3, "B")):
        picks = "・".join(sorted({N[i][m]["未知"][u]["選んだ過去"] for i, m, _ in SER}))
        ax.text(k, -0.2, f"選んだ過去: {picks}", ha="center", va="top", fontsize=8.5)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_xticks(range(4))
    ax.set_xticklabels(names)
    ax.set_ylim(-0.3, 1.25)
    ax.set_ylabel("事例内の値（2 つの物の同じさ）")
    ax.legend(fontsize=8, loc="upper right")
    ax.set_title("個体 ID を人が渡すと、どちらの読み方でも A は甲、B は乙を選んだ（上限診断。文から取り出した訳ではない）", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
