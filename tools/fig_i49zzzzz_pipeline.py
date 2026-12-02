"""I49zzzzz 段 9 の続きの図（掲示板 #174）: 各段の実出力をつないだ一本の履歴で、誤修正の罠への後報がどこに付き、翌日がどう変わったか。

python tools/fig_i49zzzzz_pipeline.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_pipeline.png]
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
KEY = "段9_各段をつないだ一本の履歴（#174）"
METHODS = (("点差の組", "#9a9a9a"), ("問いの波", "#5b4a8a"), ("文字の二つ組", "#c9a04a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_pipeline.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    cases = list(run["一本の履歴"])
    labels = ["参照（札を渡す）"] + cases
    trap = {}
    for c in cases:
        t = [x for x in run["一本の履歴"][c]["後報の行"] if x["正しい記録"] == "誤修正の罠"][0]
        trap[c] = f"→ {t['付けた'] or '付かない'}・{t['結果']}"
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw=dict(width_ratios=(1, 1)))
    for ax, key, title in ((axes[0], "当たり", "翌日の当たり（7 行中）"), (axes[1], "壊した", "翌日に読み直して壊した数")):
        for j, (m, col) in enumerate(METHODS):
            vals = [run["参照"]["翌日"][m][key]] + [run["一本の履歴"][c]["翌日"][m][key] for c in cases]
            ax.barh([i + (j - 1) * 0.26 for i in range(len(labels))], vals, 0.25, color=col, label=m)
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels([labels[0] + "\n→ 誤修正の罠・反証"] + [f"{c}\n{trap[c]}" for c in cases] if ax is axes[0] else [""] * len(labels), fontsize=8)
        ax.invert_yaxis()
        ax.set_xlim(0, 7.5)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", color="#dddddd", lw=0.6)
    axes[1].legend(fontsize=8.5, loc="lower right")
    fig.suptitle("各段の実出力をつないだ一本の履歴（掲示板 #174、作り物）: 誤修正の罠への後報の付き先と結果ごとの翌日", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
