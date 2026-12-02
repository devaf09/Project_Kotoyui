"""I49zzzzz 段 9 の続きの図（掲示板 #172）: 未確認の時に一度だけ聞き返す（群ごと × 分岐）。

python tools/fig_i49zzzzz_askback.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_askback.png]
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
KEY = "段9_一度だけ聞き返す（#172）"
GROUPS = ("明示", "言い換え", "名指しなし", "両方に言及して一方を尋ねる", "定型句")
SHORT = ("① 持ち越す", "② 答え有り", "② 答え無し", "② 引用")
PARTS = (("正しく付いた", "#5b4a8a"), ("根拠なく付いた", "#c0504d"), ("未確認", "#c9c4de"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_askback.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]["聞き返し"]
    bs = list(run)
    fig, axes = plt.subplots(1, len(GROUPS), figsize=(14.5, 4.4))
    for ax, grp in zip(axes, GROUPS):
        for i, b in enumerate(bs):
            g = run[b]["群ごと"][grp]
            y = 0
            for k, col in PARTS:
                ax.bar(i, g[k], 0.62, bottom=y, color=col, label=k if (i == 0 and grp == GROUPS[0]) else None)
                y += g[k]
            ax.text(i, g["行"] + 0.15, f"問 {g['質問回数']}", ha="center", fontsize=8)
        ax.set_xticks(range(len(bs)))
        ax.set_xticklabels(SHORT, fontsize=7.5, rotation=25)
        ax.set_ylim(0, run[bs[0]]["群ごと"][grp]["行"] + 1)
        ax.set_title(grp.replace("して", "して\n") if len(grp) > 8 else grp, fontsize=9.5)
    axes[0].set_ylabel("行の数（上の数 = 質問の回数）")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8.5, loc="lower center", ncol=3)
    fig.suptitle("未確認の時に一度だけ「どちらの用件のこと？」と聞き返す（掲示板 #172、作り物。定型句は根拠なく付けて質問しない）", fontsize=11)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
