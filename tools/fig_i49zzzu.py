"""I49zzzu の図: 状況波（場面の波）を一緒に入れた時の、場面を当てる割合と、出来事を見分ける割合（作り物。入れる数 ÷ 次元 を変える）。

python tools/fig_i49zzzu.py [--numbers docs/numbers/i49zzzu.json] [--out docs/images/i49zzzu.png] [--dims 1024] [--scenes 8]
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
COL = {"元だけ": "#9a9a9a", "ただ足す": "#c0504d", "結ぶ": "#5b4a8a", "分ける": "#4878a8"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzu.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzu.png"))
    ap.add_argument("--dims", type=int, default=1024)
    ap.add_argument("--scenes", type=int, default=8)
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = [r for r in json.load(open(a.numbers, encoding="utf-8"))["場面の波"] if r["次元"] == a.dims and r["場面の数"] == a.scenes]
    ratios = sorted({r["入れた割合"] for r in d})
    get = lambda kind, key: [next(r for r in d if r["持ち方"] == kind and r["入れた割合"] == x)[key] for x in ratios]
    xs = range(len(ratios))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.2, 4.6))
    for kind in ("結ぶ", "分ける", "ただ足す", "元だけ"):
        ax.plot(xs, get(kind, "場面を当てる"), marker="o", color=COL[kind], label=kind, ls="-" if kind in ("結ぶ", "分ける") else "--")
    ax.plot(xs, get("結ぶ", "移した出来事が両方の世界で当たる"), marker="o", mfc="white", color=COL["結ぶ"], ls=":", label="結ぶ・移した出来事が両方の世界で当たる")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("割合")
    ax.set_title(f"場面を当てる（当てずっぽうは 1/{a.scenes}）", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right")
    bx.plot(xs, get("元だけ", "出来事を見分ける_場面を渡す"), marker="o", color=COL["元だけ"], lw=3, alpha=0.6, label="元だけ")
    bx.plot(xs, get("結ぶ", "出来事を見分ける_場面を渡す"), marker="o", color=COL["結ぶ"], label="結ぶ・場面を渡す")
    bx.plot(xs, get("結ぶ", "出来事を見分ける_場面を渡さない"), marker="o", mfc="white", color=COL["結ぶ"], ls="--", label="結ぶ・場面を渡さない")
    bx.plot(xs, get("結ぶ", "出来事を見分ける_違う場面を渡す"), marker="x", color=COL["結ぶ"], ls=":", label="結ぶ・違う場面を渡す")
    bx.plot(xs, get("ただ足す", "出来事を見分ける_場面を渡す"), marker="o", color=COL["ただ足す"], ls="--", label="ただ足す")
    bx.axhline(0.5, color="gray", lw=0.8, ls=":")
    bx.set_ylim(0.42, 1.03)
    bx.set_title("入っている出来事と、入っていない出来事を見分ける（半々 = .5）", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="upper right")
    for z in (ax, bx):
        z.set_xticks(list(xs))
        z.set_xticklabels([f"{x:g}" for x in ratios])
        z.set_xlabel("入れた出来事の数 ÷ 次元")
    fig.suptitle(f"状況波（場面の波）を一緒に入れると（作り物。{a.dims} 次元、場面 {a.scenes} 個、合計の保存量は同じ）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
