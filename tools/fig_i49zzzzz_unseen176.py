"""I49zzzzz 段 9 の続きの図（掲示板 #176）: 別の書き手の未見の二日分で一度だけ数えた結果。

python tools/fig_i49zzzzz_unseen176.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_unseen176.png]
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


KEY = "段9_別の書き手の未見の二日分（#176）"
COMPARE = (("振り返りなし", "#c9c4de"), ("過去の訂正だけ", "#9a9a9a"), ("経験を持ち越す・問いの波", "#5b4a8a"), ("経験を持ち越す・文字の二つ組", "#c9a04a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_unseen176.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]["条件"]
    conds = list(run)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6))
    for ax, (key, title) in zip(axes, (("当たり", "翌日の当たり（4 行中）"), ("壊した", "翌日に読み直して壊した数"), ("手数", "翌日の手数"))):
        for j, (m, col) in enumerate(COMPARE):
            vals = [run[c]["比べ"][m]["翌日"][key] for c in conds]
            ax.bar([i + (j - 1.5) * 0.2 for i in range(len(conds))], vals, 0.19, color=col, label=m)
        labs = []
        for c in conds:
            d1 = run[c]["比べ"][COMPARE[2][0]]["初日"]
            labs.append(f"{c}\n付与 正{d1['正しい付与']}・誤{d1['誤付与']}・未{d1['未確認']}")
        ax.set_xticks(range(len(conds)))
        ax.set_xticklabels(labs, fontsize=8)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="y", color="#dddddd", lw=0.6)
    axes[0].set_ylim(0, 4.5)
    axes[1].set_ylim(0, 4.5)
    axes[2].legend(fontsize=8, loc="upper left")
    fig.suptitle("別の書き手の新しい 2 組の二日分で一度だけ数えた（掲示板 #176、固定点 #177。初日の後報 4、翌日 4 行）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
