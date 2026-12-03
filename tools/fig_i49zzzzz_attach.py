"""I49zzzzz 段 9 の続きの図（掲示板 #168）: 後報をどの記録に付けたか（群ごと、混ぜない）。

python tools/fig_i49zzzzz_attach.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_attach.png]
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
KEY = "段9_後報と記録の対応（#168）"
GROUPS = ("区別できる対", "見えない対", "引用")
PARTS = (("正しい記録に付いた", "#5b4a8a"), ("別件に誤って付いた", "#c0504d"), ("未確認", "#c9c4de"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_attach.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    ms = [k for k in run if k != "注"]
    fig, axes = plt.subplots(1, len(GROUPS), figsize=(13, 4.3), sharey=False)
    for ax, grp in zip(axes, GROUPS):
        for i, m in enumerate(ms):
            g = run[m]["群ごと"][grp]
            w = 0.25
            for j, (k, col) in enumerate(PARTS):
                ax.bar(i + (j - 1) * w, g[k], w * 0.92, color=col, label=k if (i == 0 and grp == GROUPS[0]) else None)
            ax.text(i, g["行"] + 0.6, f"両版 {g['両版で切り替わった対']}/{g['対の数']}", ha="center", fontsize=8)
        ax.set_xticks(range(len(ms)))
        ax.set_xticklabels(ms, fontsize=8.5)
        ax.set_ylim(0, run[ms[0]]["群ごと"][grp]["行"] + 1.6)
        ax.set_title(f"{grp}（{run[ms[0]]['群ごと'][grp]['行']} 行）", fontsize=10.5)
    axes[0].set_ylabel("件数（同じ名詞は 1 行で 2 つに付く）")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8.5, loc="lower center", ncol=3)
    fig.suptitle("後報はどの用件を確かめたか: 候補 2 記録への対応（掲示板 #168、作り物）", fontsize=12)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
