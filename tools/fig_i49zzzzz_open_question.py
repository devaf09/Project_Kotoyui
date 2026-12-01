"""I49zzzzz 段 3 の図: 開いている問いの板を、初めての 30 会話に一度だけ当てる（run150）。

左: 対象を当てる（各群 6 会話）。不明の群は「保留できた数」。右: 解ける 24 会話での、当たり・誤った対象・保留の内訳。

python tools/fig_i49zzzzz_open_question.py [--numbers docs/numbers/i49zzzzz_writer_reference.json] [--out docs/images/i49zzzzz_open_question.png]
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
GROUPS = ("別作業の連絡→古い問い", "別作業の質問→古い問い", "別作業の質問→新しい問い", "短い相づち→古い問い", "不明")
GLAB = ("連絡を挟む\n古い問いへ", "新しい問いを挟む\n古い問いへ", "新しい問いに\n先に答える", "相づちの後\n古い問いへ", "不明\n（保留できた数）")
METHODS = ("板・決め手が無ければ保留", "開いている問いの板", "板・「？」を見ない", "直前の対象・新しい方", "直前の対象・一つだけ", "直近名")
SHORT = ("板（迷えば保留）", "板（新しい問い優先）", "板（？を見ない）", "run148 新しい方", "run148 一つだけ", "直近名")
COLS = ("#5b4a8a", "#9a8cc4", "#cfc8e6", "#c48a5b", "#e3c3a4", "#7f9fc4")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_writer_reference.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_open_question.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run150"]["対象を当てる"]
    fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.2), gridspec_kw={"width_ratios": [1.9, 1]})
    ax = axes[0]
    w = 0.8 / len(METHODS)
    for i, g in enumerate(GROUPS):
        for j, m in enumerate(METHODS):
            e = d[m][g]
            v = sum(e["保留"].values()) if g == "不明" else e["当たり"]
            x = i + (j - (len(METHODS) - 1) / 2) * w
            ax.bar(x, v, w * 0.92, color=COLS[j], label=SHORT[j] if i == 0 else None)
            ax.text(x, v + 0.08, str(v), ha="center", fontsize=7.5)
    ax.axhline(6, color="gray", lw=0.8, ls=":")
    ax.axvline(3.5, color="#bbb", lw=0.8)
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels(GLAB, fontsize=8.5)
    ax.set_ylim(0, 8.4)
    ax.set_yticks(range(0, 7, 2))
    ax.set_ylabel("当たり（6 会話中）")
    ax.set_title("対象を当てる（照会対象を渡さない）", fontsize=10)
    ax.legend(fontsize=7.5, frameon=False, loc="upper center", ncol=3)
    ax = axes[1]
    for j, m in enumerate(METHODS):
        hit = sum(d[m][g]["当たり"] for g in GROUPS[:4])
        hold = sum(sum(d[m][g]["保留"].values()) for g in GROUPS[:4])
        wrong = 24 - hit - hold
        ax.barh(j, hit, color="#5b8a5b", label="当たり" if j == 0 else None)
        ax.barh(j, hold, left=hit, color="#c9c9c9", label="保留（誤って）" if j == 0 else None)
        ax.barh(j, wrong, left=hit + hold, color="#c46a5b", label="誤った対象" if j == 0 else None)
        for v, x0 in ((hit, 0), (hold, hit), (wrong, hit + hold)):
            if v:
                ax.text(x0 + v / 2, j, str(v), ha="center", va="center", fontsize=8, color="white" if x0 != hit or v == hit and x0 == 0 else "black")
    ax.set_yticks(range(len(METHODS)))
    ax.set_yticklabels(SHORT, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 6))
    ax.set_xlabel("解ける 24 会話")
    ax.set_title("解ける会話の内訳", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3)
    fig.suptitle("開いている問いの板を、初めての 30 会話に一度だけ当てる（run150、研究担当の場面の指定 #93、新しい書き手 3 つ）\n"
                 "板の決まりは run149 の 30 会話を見て作った（そこでは 24 / 24）。ここでは 15 / 24", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
