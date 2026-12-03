"""I49zzzzz 段 9 の続きの図（掲示板 #166）: 持ち越す経験の表し方ごとの翌日の当たり（群ごと、混ぜない）。

python tools/fig_i49zzzzz_reflect_wave.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_reflect_wave.png]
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
KEY = "段9_経験を問いの波で（#166）"
GROUPS = ("区別できる対", "語が違う似た用件", "語が同じで用件が違う", "限界の対")
COLS = ("#c9c4de", "#e8a09a", "#5b4a8a", "#8e86b5", "#b0b0b0")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_reflect_wave.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
    for ax, (key, title) in zip(axes, (("主", "主: 後報が本当の事を言う世界・参照"), ("別掲_自力", "別掲: 誤更新に似た別件の世界・自力"))):
        ms = list(run[key]["方式"])
        w = 0.16
        for j, (m, col) in enumerate(zip(ms, COLS)):
            g = run[key]["方式"][m]["群ごと"]
            xs = [i + (j - 2) * w for i in range(len(GROUPS))]
            ax.bar(xs, [g[k]["当たり"] / g[k]["行"] for k in GROUPS], w * 0.92, color=col, label=m)
            for x, k in zip(xs, GROUPS):
                ax.text(x, g[k]["当たり"] / g[k]["行"] + 0.02, f"{g[k]['当たり']}/{g[k]['行']}", ha="center", fontsize=6.5)
        ax.set_xticks(range(len(GROUPS)))
        ax.set_xticklabels([g.replace("で", "で\n", 1) if len(g) > 7 else g for g in GROUPS], fontsize=8.5)
        ax.set_ylim(0, 1.2)
        ax.set_title(title, fontsize=10.5)
    axes[0].set_ylabel("翌日の当たりの割合（群ごと）")
    fig.suptitle("持ち越す経験の表し方: 点差の組 / 問いの波 / 文字の二つ組（掲示板 #166、作り物。限界の対はどれも 1/2）", fontsize=11.5)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8, loc="lower center", ncol=5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
