"""I49zzzy 段 2 の図: 状態を、語の順と掛かり方まで入れて読む（run145 = 開発用の 2 表、run146 = 新しい 18 文と 3 対）。

左: 読み方ごとの当たりの割合。開発用の 2 表（q26 の 18 文、q25 の 12 文）と、条件を決めた後に 1 回だけ当てた新しい 18 文（q27）。
右: 対象を指定する 3 対（q27）。両方当たり / 片方だけ / 両方外れ の対の数と、2 文を同じ状態と読んだ対の数（ひし形）。

python tools/fig_i49zzzy_state_order.py [--numbers docs/numbers/i49zzzy_state_words.json] [--out docs/images/i49zzzy_state_order.png]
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
SHORT = {"文字の数え": "文字の\n数え", "見出し語・全部の語": "見出し語\n全部の語", "隣り合う 2 語": "隣り合う\n2 語", "述語と後ろに付く語": "述語と\n後ろの語", "述語と後ろに付く語・順を落とす": "同・順を\n落とす",
         "掛かり方の組": "掛かり方\nの組", "全部の語 + 述語と後ろに付く語": "全部の語 +\n述語と後ろ\n（主）", "対象に掛かる述語": "対象に\n掛かる述語"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzy_state_words.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzy_state_order.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    dev, new = d["run145_語の順と掛かり方（開発用）"], d["run146_新しい18文と3対（1回だけ）"]
    sets = [("開発用 q26（18 文）", dev["評価の表ごと"]["q26_state_eval_v1.tsv"], "#c9c1e3"), ("開発用 q25（12 文）", dev["評価の表ごと"]["q25_state_eval_v1.tsv"], "#9d91c9"),
            ("新しい q27（18 文、1 回だけ）", new["評価の表ごと"]["q27_state_eval_v1.tsv"], "#3b2f63")]
    reads = dev["読み方"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15.0, 5.2), gridspec_kw=dict(width_ratios=[1.75, 1]))
    for j, (lab, t, col) in enumerate(sets):
        by = {r["読み方"]: r for r in t["まとめ"]}
        for i, rd in enumerate(reads):
            x = i + (j - 1) * 0.27
            ax.bar(x, by[rd]["当たり"] / by[rd]["行"], 0.25, color=col, label=lab if i == 0 else None)
            ax.text(x, by[rd]["当たり"] / by[rd]["行"] + 0.015, str(by[rd]["当たり"]), ha="center", fontsize=8)
    ax.set_xticks(range(len(reads)))
    ax.set_xticklabels([SHORT[r] for r in reads], fontsize=8.5)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("当たりの割合（棒の上 = 当たった文の数）")
    ax.set_title("状態の言い換えを読む（一番近い学びの例。評価の文の題材は学びから抜く）", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=3)
    pr = {r["読み方"]: r for r in new["対象を指定する対"]["読み方ごと"]}
    parts = (("両方当たり", "#4a7aa8"), ("片方だけ", "#bdbdbd"), ("両方外れ", "#c0504d"))
    for i, rd in enumerate(reads):
        bottom = 0
        for nm, col in parts:
            v = pr[rd][nm]
            bx.bar(i, v, 0.6, bottom=bottom, color=col, label=nm if i == 0 else None)
            if v:
                bx.text(i, bottom + v / 2, str(v), ha="center", va="center", fontsize=9, color="black" if nm == "片方だけ" else "white")
            bottom += v
        bx.scatter([i], [pr[rd]["同じ状態と読んだ対"]], marker="D", s=34, color="#d9822b", zorder=3, label="2 文を同じ状態と読んだ対" if i == 0 else None)
    bx.set_xticks(range(len(reads)))
    bx.set_xticklabels([SHORT[r].replace("\n（主）", "") for r in reads], fontsize=7.5)
    bx.set_ylim(0, 4.3)
    bx.set_yticks(range(0, 4))
    bx.set_ylabel("対の数（3 対中）")
    bx.set_title("対象を指定する 3 対（ほぼ同じ語で、状態が逆）", fontsize=10)
    bx.legend(fontsize=8, frameon=False, loc="upper center", ncol=2)
    fig.suptitle("状態を、語の順と掛かり方まで入れて読む（run145・run146）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
