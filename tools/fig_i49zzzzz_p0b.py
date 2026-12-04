"""I49zzzzz P0-B の図（掲示板 #181・#201、固定点 #202）: 表し方 9 列の、個別参照の向きの得点差・同点 2 設問の差・保存量。

python tools/fig_i49zzzzz_p0b.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b.png]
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
KEY = "P0-B_表し方の比べ（#201）"
PARTS = (("記憶", "#5b4a8a"), ("鍵表", "#c9a04a"), ("側の表", "#9a9a9a"), ("索引", "#b5443a"), ("一時領域", "#7fa67f"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    cols = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["列"]
    names = list(cols)
    short = [n.split(" ")[0] + ("＊" if cols[n]["外から渡した情報"] != "なし" else "") for n in names]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.4), gridspec_kw=dict(width_ratios=[1.5, 1, 1]))
    ax = axes[0]
    for x, n in enumerate(names):
        rows = cols[n]["行"]
        for i, r in enumerate(rows):
            ref = 0 if r["数値参照"][0] > r["数値参照"][1] else 1
            m = r["生得点"][ref] - r["生得点"][1 - ref]
            ax.plot(x + (i - 13.5) * 0.024, m, "o", ms=4.2, color="#b5443a" if r["変わった"] else "#5b4a8a", alpha=0.85)
        ax.text(x, 4.75, f"{cols[n]['判定が変わった']} / 28", ha="center", fontsize=9, color="#b5443a" if cols[n]["判定が変わった"] else "#333333")
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(short, fontsize=9)
    ax.set_ylim(-0.6, 5.1)
    ax.set_ylabel("個別参照が大きいとした側 − 反対側（生得点の差）", fontsize=8.5)
    ax.set_title("28 設問の得点差（0 より下 = 個別参照から判定が変わった。上の数 = 変わった設問）", fontsize=9.5)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    ax = axes[1]
    for x, n in enumerate(names):
        for k, t in enumerate(cols[n]["同点の設問"]):
            ax.bar(x + (k - 0.5) * 0.38, t["差"], 0.34, color=("#5b4a8a", "#c9a04a")[k], label=t["記録"] if x == 0 else None)
            if t["側"] is None:
                ax.text(x + (k - 0.5) * 0.38, 0.03, "保留", ha="center", fontsize=6.5, rotation=90)
            elif abs(t["差"]) < 1e-3:
                ax.text(x + (k - 0.5) * 0.38, -0.03, "−6e-8", ha="center", va="top", fontsize=6.5, rotation=90)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(short, fontsize=9)
    ax.set_ylim(-0.62, 0.2)
    ax.set_ylabel("側 1 − 側 2（個別参照は 0）", fontsize=8.5)
    ax.set_title("数値同点の 2 設問（別集計。0 でなければ側が決まる）", fontsize=9.5)
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    ax = axes[2]
    for x, n in enumerate(names):
        b = 0
        for p, color in PARTS:
            v = cols[n]["保存量"][p] / 1024
            ax.bar(x, v, 0.7, bottom=b, color=color, label=p if x == 0 else None)
            b += v
        ax.text(x, b + 1.5, f"{b:.1f}" if b < 1 else f"{b:.0f}", ha="center", fontsize=8)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(short, fontsize=9)
    ax.set_ylim(0, 112)
    ax.set_ylabel("キロバイト", fontsize=8.5)
    ax.set_title("保存量（記憶 / 鍵表 / 側の表 / 索引 / 一時領域 を別々に）", fontsize=9.5)
    ax.legend(fontsize=8, loc="upper left", ncol=2)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("P0-B 表し方の比べ（掲示板 #201、固定点 #202。作り物、4 記録 28 設問を一度だけ数えた。＊ = 外から情報を渡した列。R は表現と束ね方が C と同時に違う）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
