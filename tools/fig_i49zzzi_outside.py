"""I49zzzi（外の予想の仕組み）の図: 左は先の文の向きの見分け、右は内面の先の誤差の比。数は docs/numbers/i49zzzi_outside.json。

python tools/fig_i49zzzi_outside.py --in docs/numbers/i49zzzi_outside.json --out docs/images/i49zzzi_outside.png
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.src, encoding="utf-8"))
    hs = list(d["順のまま"]["先"])
    cols = ("#4c78a8", "#f58518", "#54a24b")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.2, 4.8), gridspec_kw=dict(width_ratios=(1.25, 1)))
    names = list(d["順のまま"]["先"]["1"])
    w = 0.26
    for j, h in enumerate(hs):
        y = [d["順のまま"]["先"][h][n]["見分け"] for n in names]
        x = [i + (j - 1) * w for i in range(len(names))]
        ax.barh(x, [v - 0.5 for v in y], height=w, left=0.5, color=cols[j], label=f"先 {h} 文")
        ax.plot([d["並べ替え"]["先"][h][n]["見分け"] for n in names], x, "k|", markersize=9, label="並べ替えた世界" if j == 0 else None)
        for xi, v in zip(x, y):
            ax.text(v + 0.003, xi, f"{v:.3f}".lstrip("0"), va="center", fontsize=8)
    ax.axvline(0.5, color="gray", lw=1)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlim(0.49, 0.66)
    ax.set_xlabel("見分け（当てずっぽう .5）")
    ax.set_title("先の文の向きを言い当てる")
    ax.legend(loc="lower right", fontsize=9)
    inn = list(d["順のまま"]["内面の先の誤差の比"]["1"])
    for j, h in enumerate(hs):
        y = [d["順のまま"]["内面の先の誤差の比"][h][n] for n in inn]
        x = [i + (j - 1) * w for i in range(len(inn))]
        bx.barh(x, [v - 1.0 for v in y], height=w, left=1.0, color=cols[j])
        bx.plot([d["並べ替え"]["内面の先の誤差の比"][h][n] for n in inn], x, "k|", markersize=9)
        for xi, v in zip(x, y):
            bx.text(max(v, 1.0) + 0.07, xi, f"{v:.2f}", va="center", ha="left", fontsize=8)
    bx.axvline(1.0, color="gray", lw=1)
    bx.set_yticks(range(len(inn)))
    bx.set_yticklabels(inn)
    bx.invert_yaxis()
    bx.set_xlim(0.6, 1.85)
    bx.set_xlabel("誤差の比（今の内面をそのまま置く = 1。小さいほど良い）")
    bx.set_title("h 刻み先の内面を言い当てる")
    fig.suptitle("外の予想の仕組み（Chronos-2）を同じ問いに当てる（青空文庫 5 作品の平均）")
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
