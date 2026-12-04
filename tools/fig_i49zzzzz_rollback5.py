"""I49zzzzz 段 9 の続きの図（掲示板 #194 の (c)、固定点 #196）: 波から対象の寄与を引く算術の確認。

python tools/fig_i49zzzzz_rollback5.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback5.png]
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
KEY = "段9_波から寄与を引く算術の確認（#194 c）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback5.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    ax = axes[0]
    xs, ys = [], []
    for sc in res["場面"].values():
        for r in sc["記録ごと"].values():
            xs += r["引いた"]
            ys += r["足し直した"]
    ax.plot([0, 5], [0, 5], color="#9a9a9a", lw=0.8)
    ax.scatter(xs, ys, s=22, color="#5b4a8a", zorder=3)
    ax.set_xlabel("全部の波から一度だけ引いた波の読み出し", fontsize=9)
    ax.set_ylabel("寄与 0 で足し直した波の読み出し", fontsize=9)
    ax.set_title(f"引く と 足し直す は同じ（56 点、最大残差 {res['まとめ']['最大残差']:.1e}）", fontsize=10)
    ax = axes[1]
    good_x, good_y, bad_x, bad_y = [], [], [], []
    for sc in res["場面"].values():
        for r in sc["記録ごと"].values():
            d_ref = r["数値参照"][0] - r["数値参照"][1]
            d_wave = r["引いた"][0] - r["引いた"][1]
            (good_x if (d_ref > 0) == (d_wave > 0) else bad_x).append(d_ref)
            (good_y if (d_ref > 0) == (d_wave > 0) else bad_y).append(d_wave)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.axvline(0, color="#333333", lw=0.8)
    ax.plot([-4, 4], [-4, 4], color="#9a9a9a", lw=0.8)
    ax.scatter(good_x, good_y, s=26, color="#5b4a8a", zorder=3, label=f"同じ側（{len(good_x)}）")
    ax.scatter(bad_x, bad_y, s=40, color="#b5443a", marker="x", zorder=4, label=f"側が違う（{len(bad_x)}）")
    ax.set_xlabel("数値参照の差（側 1 − 側 2）", fontsize=9)
    ax.set_ylabel("波の読み出しの差（側 1 − 側 2）", fontsize=9)
    ax.set_title("波の読み出し 対 数値参照（28 記録）", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    ax = axes[2]
    names = list(res["鍵の重なり"])
    ax.bar(range(len(names)), [res["鍵の重なり"][n] for n in names], 0.6, color="#c9a04a")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels([n.replace("×", "\n×") for n in names], fontsize=7.5)
    ax.set_ylim(0, 0.35)
    ax.set_title("記録の鍵どうしの重なり（初日の問いの文の波）", fontsize=10)
    for ax in axes:
        ax.grid(color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("波から対象の寄与を引く算術の確認（掲示板 #194 c、固定点 #196。作り物、一度だけ数えた。1024 次元、complex64）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
