"""I49zzzzz 段 9 の続きの図（掲示板 #185、固定点 #186）: 戻した訂正が次の振り返りでまた入るか。3 方式 × 6 種の入力。

python tools/fig_i49zzzzz_rollback_guard.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback_guard.png]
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
KEY = "段9_戻した訂正の再発を止める（#185）"
COLS = ("#9a9a9a", "#c9a04a", "#5b4a8a")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback_guard.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["入力"]
    kinds = list(run)
    guards = list(run[kinds[0]])
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))
    for ax, key, title in ((axes[0], "訂正がまた入った", "戻した訂正と同じ解釈に戻った記録（戻した 2 件中）"), (axes[1], "戻した根拠をまた読んだ", "反証された根拠の発話をまた根拠にした記録（2 件中）")):
        for j, g in enumerate(guards):
            vals = [run[k][g][key] for k in kinds]
            ax.bar([i + (j - 1) * 0.27 for i in range(len(kinds))], vals, 0.25, color=COLS[j], label=g)
            for i, v in enumerate(vals):
                ax.text(i + (j - 1) * 0.27, v + 0.04, str(v), ha="center", fontsize=8)
        ax.set_xticks(range(len(kinds)))
        ax.set_xticklabels([k.replace("・", "\n").replace("による", "\nによる").replace("への", "\nへの") for k in kinds], fontsize=7.5)
        ax.set_yticks([0, 1, 2])
        ax.set_ylim(0, 2.9)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    axes[0].axvspan(2.5, 3.5, color="#eeeaf6", zorder=0)
    axes[0].text(3, 2.6, "独立した新しい根拠\n（止めないのが狙い）", ha="center", fontsize=8)
    axes[0].axvspan(-0.5, 2.5, color="#f7f1e3", zorder=0)
    axes[0].text(1, 2.6, "同じ根拠の繰り返し（入れば再発）", ha="center", fontsize=8)
    axes[1].legend(fontsize=8, loc="upper right")
    fig.suptitle("戻した訂正は次の振り返りでまた入るか（掲示板 #185、固定点 #186。作り物、一度だけ数えた）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
