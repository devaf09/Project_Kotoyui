"""I49zzzv の図: 合わせ方「手掛かりの無い側は数えない」を、別の 30 問で確かめる（run141）。

左: 一位・10 位以内・100 位以内の問いの数（30 問中）。
右: 問いごとの順位（横 = 順位の平均で合わせる、縦 = 無い側は数えない）。正解の行の文字の点が 0 の問いは別の印。

python tools/fig_i49zzzv_abstain.py [--numbers docs/numbers/i49zzzv.json] [--out docs/images/i49zzzv_abstain.png]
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
KEY = "run141_別の30問で決まりを確かめる"
CHARS = "文字 2 つ組の数え（珍しさの重み）"
FIXED = "文字 + 属性・全部の語・珍しさ"
RULE = FIXED + "・無い側は数えない"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzv.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzv_abstain.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    by = {m["検索"]: m for m in d["検索"]}
    rows = [("文字だけ", CHARS), ("文字 +\n見出し語", "文字 + 見出し語・珍しさ"), ("文字 + 属性\n（順位の平均）", FIXED),
            ("文字 + 属性\n（無い側は\n数えない）", RULE), ("入れ替えた属性\n（無い側は\n数えない）", "文字 + 属性を入れ替えた・全部の語・珍しさ・無い側は数えない"),
            ("属性だけ", "属性・全部の語・珍しさ")]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.6, 5.2), gridspec_kw=dict(width_ratios=[1.7, 1]))
    parts = (("一位", "#3b2f63"), ("十位以内", "#7d6fb0"), ("百位以内", "#c9c1e3"))
    for i, (_, nm) in enumerate(rows):
        for j, (k, col) in enumerate(parts):
            v = by[nm]["全体"][k]
            x = i + (j - 1) * 0.27
            ax.bar(x, v, 0.25, color=col, label={"一位": "一位", "十位以内": "10 位以内", "百位以内": "100 位以内"}[k] if i == 0 else None)
            ax.text(x, v + 0.25, str(v), ha="center", fontsize=8.5)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([r[0] for r in rows], fontsize=8.5)
    ax.set_ylim(0, 22)
    ax.set_yticks(range(0, 21, 5))
    ax.set_ylabel("問いの数（30 問中）")
    ax.set_title("正解の行の順位", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=3)
    qs = d["問いごと"]
    for zero, col, mk, lab in ((False, "#4878a8", "o", "正解の行に文字の重なりが有る（18 問）"), (True, "#d9822b", "^", "文字の重なりが 0（12 問）")):
        sel = [q for q in qs if q["手掛かり"]["正解の行の文字の点が_0"] == zero]
        bx.scatter([q["順位"][FIXED] for q in sel], [q["順位"][RULE] for q in sel], s=34, color=col, marker=mk, alpha=0.8, label=lab)
    bx.plot([1, d["行の合計"]], [1, d["行の合計"]], color="gray", lw=0.8, ls=":")
    bx.set_xscale("log")
    bx.set_yscale("log")
    bx.set_xlabel("順位の平均で合わせた時の順位")
    bx.set_ylabel("無い側は数えない、にした時の順位")
    bx.set_title("問いごと（線より下 = 決まりで上がった）", fontsize=10)
    bx.legend(fontsize=8, frameon=False, loc="upper left")
    fig.suptitle("合わせ方「手掛かりの無い側は数えない」を、別の 30 問で確かめる（2,722 行、run141）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
