"""I49zzzzz の図: 状態の読み方を固定し、対象の受け渡しだけを変えて読む（run148）。

左: 解ける 4 条件の当たり（各 24 照会）。棒 = 読み方。右: 対応不明（12 照会）で、保留した数（特定不能 / 手掛かり無し）と、状態を返した数。

python tools/fig_i49zzzzz_task_reference.py [--numbers docs/numbers/i49zzzzz_task_reference.json] [--out docs/images/i49zzzzz_task_reference.png]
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
METHODS = ("上限 人の対応を渡す", "今の方式", "答えの中だけ", "直前の対象・新しい方", "直前の対象・一つだけ", "確かめの世界")
SHORT = ("上限", "今の方式", "答えの中だけ", "直前・新しい方", "直前・一つだけ", "確かめの世界")
COLS = ("#3a3a3a", "#b0b0b0", "#7f9fc4", "#5b4a8a", "#c48a5b", "#dcdcdc")
CONDS = ("明記", "前者後者", "対話明記", "対話省略")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_task_reference.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_task_reference.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run148"]["条件ごと"]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.0), gridspec_kw={"width_ratios": [2.6, 1]})
    ax = axes[0]
    w = 0.13
    for i, c in enumerate(CONDS):
        for j, m in enumerate(METHODS):
            v = d[c]["読み方ごと"][m]["当たり"]
            x = i + (j - 2.5) * w
            ax.bar(x, v, w * 0.92, color=COLS[j], edgecolor="#666" if j == 5 else None, lw=0.5, label=SHORT[j] if i == 0 else None)
            ax.text(x, v + 0.3, str(v), ha="center", fontsize=7.5)
    ax.axhline(24, color="gray", lw=0.8, ls=":")
    ax.set_xticks(range(len(CONDS)))
    ax.set_xticklabels(CONDS, fontsize=10)
    ax.set_ylim(0, 31)
    ax.set_yticks(range(0, 25, 6))
    ax.set_ylabel("当たり（24 照会中）")
    ax.set_title("解ける 4 条件", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="upper center", ncol=6)
    ax = axes[1]
    u = d["対応不明"]["読み方ごと"]
    for j, m in enumerate(METHODS):
        h = u[m]["保留"]
        a1, a2, st = h.get("特定不能", 0), h.get("手掛かり無し", 0) + h.get("同点", 0), u[m]["状態を返した"]
        ax.barh(j, a1, color="#5b4a8a", label="特定不能と返す" if j == 0 else None)
        ax.barh(j, a2, left=a1, color="#b9b2d0", label="手掛かり無し（対象が見つからない）" if j == 0 else None)
        ax.barh(j, st, left=a1 + a2, color="#c46a5b", label="状態を返した（外れ）" if j == 0 else None)
    ax.set_yticks(range(len(METHODS)))
    ax.set_yticklabels(SHORT, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 12)
    ax.set_xticks(range(0, 13, 3))
    ax.set_xlabel("対応不明の 12 照会")
    ax.set_title("対応不明（正解 = 特定不能）", fontsize=10)
    ax.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=1)
    fig.suptitle("run147 の状態の読み方を固定し、対象の渡し方だけを変える（run148、研究担当の表 #83、創作 6 題材）\n上限 = 名前を書いた版を写す。直前・新しい方 = 名前の無い答えを、直前の問いで最後に名前が出た対象の話として読む", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
