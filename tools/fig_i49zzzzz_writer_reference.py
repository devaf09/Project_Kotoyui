"""I49zzzzz 段 2 の図: 別の書き手の会話で、対象の受け渡しを見る（run149）。

左: 対象を当てる（各群 6 会話）。右: 状態を読む（照会対象を渡す）。不明の群だけは「保留できた数」を描く。

python tools/fig_i49zzzzz_writer_reference.py [--numbers docs/numbers/i49zzzzz_writer_reference.json] [--out docs/images/i49zzzzz_writer_reference.png]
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
GROUPS = ("相づち・一致", "相づち・不一致", "割り込み・一致", "割り込み・不一致", "不明")
GLAB = ("相づち\n一致", "相づち\n不一致", "割り込み\n一致", "割り込み\n不一致", "不明\n（保留できた数）")
HOLDS = ("手掛かり無し", "同点", "特定不能")


def value(e, g):
    return sum(e[g]["保留"].values()) if g == "不明" else e[g]["当たり"]


def panel(ax, d, methods, short, cols, title):
    w = 0.8 / len(methods)
    for i, g in enumerate(GROUPS):
        for j, m in enumerate(methods):
            v = value(d[m], g)
            x = i + (j - (len(methods) - 1) / 2) * w
            ax.bar(x, v, w * 0.92, color=cols[j], edgecolor="#666" if cols[j] == "#e4e4e4" else None, lw=0.5, label=short[j] if i == 0 else None)
            ax.text(x, v + 0.08, str(v), ha="center", fontsize=7.5)
    ax.axhline(6, color="gray", lw=0.8, ls=":")
    ax.axvline(3.5, color="#bbb", lw=0.8)
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels(GLAB, fontsize=8.5)
    ax.set_ylim(0, 8.2)
    ax.set_yticks(range(0, 7, 2))
    ax.set_ylabel("当たり（6 会話中）")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7.5, frameon=False, loc="upper center", ncol=3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_writer_reference.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_writer_reference.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run149"]
    fig, axes = plt.subplots(1, 2, figsize=(14.2, 5.0), gridspec_kw={"width_ratios": [1, 1.5]})
    panel(axes[0], d["対象を当てる"], ("直近名", "直前の対象・新しい方", "直前の対象・一つだけ"), ("直近名", "直前・新しい方", "直前・一つだけ"),
          ("#7f9fc4", "#5b4a8a", "#c48a5b"), "対象を当てる（照会対象を渡さない）")
    panel(axes[1], d["状態を読む"], ("対象を渡して最終発話を読む", "今の方式", "答えの中だけ", "直前の対象・新しい方", "直前の対象・一つだけ", "確かめの世界"),
          ("対象を渡して最終発話", "今の方式", "答えの中だけ", "直前・新しい方", "直前・一つだけ", "確かめの世界"),
          ("#3a3a3a", "#b0b0b0", "#7f9fc4", "#5b4a8a", "#c48a5b", "#e4e4e4"), "状態を読む（照会対象を渡す）")
    fig.suptitle("別の書き手（新しく立てた Claude 3 つ）が書いた 30 会話で、対象の受け渡しを見る（run149、研究担当の場面の指定 #85）\n"
                 "読み方は run147・run148 のまま。一致 = 最後に名前が出る作業が最終返答の対象と同じ", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
