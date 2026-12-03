"""I49zzzzz 段 9 の続きの図（掲示板 #170）: 照会の種類ごとに、波だけ / 文字だけ / 固有の手掛かりだけ が後報をどこに付けたか。

python tools/fig_i49zzzzz_attach_cues.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_attach_cues.png]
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
KEY = "段9_用件固有の手掛かり（#170）"
GROUPS = ("明示", "言い換え", "名指しなし", "両方に言及して一方を尋ねる", "定型句の反例")
MS = ("問いの波だけ", "文字の二つ組だけ", "固有の手掛かりだけ")
PARTS = (("正しく付けた", "#5b4a8a"), ("別件へ付けた", "#c0504d"), ("未確認", "#c9c4de"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_attach_cues.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    fig, axes = plt.subplots(1, len(GROUPS), figsize=(14, 4.2), sharey=False)
    for ax, grp in zip(axes, GROUPS):
        for i, m in enumerate(MS):
            g = run[m]["群ごと"][grp]
            b = 0
            for k, col in PARTS:
                ax.bar(i, g[k], 0.6, bottom=b, color=col, label=k if (i == 0 and grp == GROUPS[0]) else None)
                if g[k]:
                    ax.text(i, b + g[k] / 2, str(g[k]), ha="center", va="center", fontsize=8, color="white" if col != "#c9c4de" else "black")
                b += g[k]
        ax.set_xticks(range(len(MS)))
        ax.set_xticklabels(["波", "文字", "固有"], fontsize=9)
        ax.set_title(grp.replace("して", "して\n") if len(grp) > 8 else grp, fontsize=9.5)
    axes[0].set_ylabel("行の数")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8.5, loc="lower center", ncol=3)
    fig.suptitle("用件に固有の手掛かりが照会に出ていたか（掲示板 #170、作り物。名指しなしは止められたかで見る）", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
