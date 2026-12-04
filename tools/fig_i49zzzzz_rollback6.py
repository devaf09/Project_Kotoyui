"""I49zzzzz 段 9 の続きの図（掲示板 #198、固定点 #199）: 記録の鍵だけを替えた時の 8 本の内積と、読み出しの漏れ。

python tools/fig_i49zzzzz_rollback6.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback6.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KEY = "段9_記録の鍵だけを替える（#198）"
TERMS = (("自分の項", "#5b4a8a"), ("別の記録の同じ側", "#b5443a"), ("同じ記録の反対側", "#9a9a9a"), ("別の記録の反対側", "#c9a04a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback6.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    kinds = [k for k in res if k in ("問い鍵", "ID 鍵")]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.2), gridspec_kw=dict(width_ratios=[1, 1, 1.5]))
    for ax, k in zip(axes[:2], kinds):
        g = np.array(res[k]["八本の内積"]["行列"])
        off = np.abs(g - np.diag(np.diag(g)))
        im = ax.imshow(off, cmap="Purples", vmin=0, vmax=0.3)
        names = [n.replace("・", "\n") for n in res[k]["八本の内積"]["名前"]]
        ax.set_xticks(range(8))
        ax.set_yticks(range(8))
        ax.set_xticklabels(names, fontsize=6.5)
        ax.set_yticklabels(names, fontsize=6.5)
        for i in range(8):
            for j in range(8):
                if i != j:
                    ax.text(j, i, f"{g[i][j]:.2f}", ha="center", va="center", fontsize=6.5, color="white" if off[i][j] > 0.17 else "#333333")
        s = res[k]["まとめ"]
        ax.set_title(f"{k}: 「鍵 × 側」8 本の内積（対角を除く）\n側が違う {s['側が違う']} / 28、非対象の変化の最大 {s['非対象の読み出しの変化の最大']:.2f}", fontsize=9.5)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax = axes[2]
    flips = res["問い鍵で側が違った記録を 2 つの鍵で"]
    labels, x = [], 0
    for fl in flips:
        for k in kinds:
            for side in (0, 1):
                bottom_p, bottom_n = 0.0, 0.0
                for name, color in TERMS:
                    v = fl[k]["項"][side][name]
                    b = bottom_p if v >= 0 else bottom_n
                    ax.bar(x, v, 0.8, bottom=b, color=color, label=name if x == 0 else None)
                    if v >= 0:
                        bottom_p += v
                    else:
                        bottom_n += v
                ax.text(x, bottom_p + 0.06, f"参照\n{fl[k]['数値参照'][side]:g}", ha="center", fontsize=6.5)
                labels.append(f"{'問' if k == '問い鍵' else 'ID'}\n側{side + 1}")
                x += 1
            x += 0.4
        x += 0.8
    ticks = []
    x = 0
    for fl in flips:
        for k in kinds:
            ticks += [x, x + 1]
            x += 2.4
        x += 0.8
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=7)
    for i, fl in enumerate(flips):
        ax.text(i * 5.6 + 1.7, 3.05, f"{fl['場面'].split(' ')[0]}・{fl['記録']}", ha="center", fontsize=8)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_ylim(-0.4, 3.3)
    ax.set_title("問い鍵で側が違った 4 記録の読み出しを項に分ける（内積 × 記入量）", fontsize=9.5)
    ax.legend(fontsize=7.5, loc="upper right", ncol=2, bbox_to_anchor=(1.0, 0.9))
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("記録の鍵だけを替える（掲示板 #198、固定点 #199。作り物、一度だけ数えた。ID 鍵は正しい記録が既知の参照条件）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
