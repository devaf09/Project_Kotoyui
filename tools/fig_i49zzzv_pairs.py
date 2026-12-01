"""I49zzzv の図: 人が付けた言い換えの対で、問いの語から本文の語が棚の語の中で何番目に来るか（run130）。左 = 30 組の分け、右 = 採点した対の順位と、比べ役の順位の真ん中。

python tools/fig_i49zzzv_pairs.py [--numbers docs/numbers/i49zzzv.json] [--out docs/images/i49zzzv_pairs.png]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzv.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzv_pairs.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run130_人が付けた対"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.2, 4.4), gridspec_kw=dict(width_ratios=[1, 1.25]))
    cls = d["そのまま"]["分け"]
    rows = [("句どうし\n（採点しない）", cls["句どうし（採点しない）"], "#c9c9c9"), ("問いの語に\n項目が無い", cls["問いの語に項目が無い"], "#c9c9c9"), ("相方が\n棚の語に無い", cls["相方が棚の語に無い"], "#c9c9c9"),
            ("採点した", d["そのまま"]["採点した対"], "#5b4a8a")]
    for i, (nm, v, col) in enumerate(rows):
        ax.bar(i, v, 0.6, color=col)
        ax.text(i, v + 0.3, str(v), ha="center", fontsize=9)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([r[0] for r in rows], fontsize=8.5)
    ax.set_ylim(0, 23)
    ax.set_ylabel("対の数")
    ax.set_title(f"言い換えの対 {d['対の数']} 組の分け", fontsize=10)
    ranks = sorted(r["順位"] for r in d["対ごと"] if r["順位"] is not None)
    bx.scatter(ranks, [0] * len(ranks), s=70, color="#5b4a8a", zorder=3, label=f"採点した {len(ranks)} 組の順位")
    bx.axvline(d["そのまま"]["順位の真ん中"], color="#5b4a8a", lw=1.2, label=f"真ん中（{d['そのまま']['順位の真ん中']:g} 位）")
    bx.axvline(d["属性を入れ替えた"]["順位の真ん中"], color="#9a9a9a", lw=1.2, ls="--", label=f"属性を入れ替えた時の真ん中（{d['属性を入れ替えた']['順位の真ん中']:g} 位）")
    sh = [s["順位の真ん中"] for s in d["相方をずらした"]]
    bx.axvspan(min(sh), max(sh), color="#c0504d", alpha=0.25, label=f"相方をずらした時の真ん中（{min(sh):g}〜{max(sh):g} 位）")
    bx.axvline(d["そのまま"]["k"], color="black", lw=0.8, ls=":", label=f"{d['そのまま']['k']} 位")
    bx.set_xscale("log")
    bx.set_xlim(1, d["そのまま"]["棚の語の数"])
    bx.set_ylim(-1, 3.2)
    bx.set_yticks([])
    bx.set_xlabel(f"本文の語の順位（棚の語 {d['そのまま']['棚の語の数']} 個の中で。左ほど良い）")
    bx.legend(fontsize=8.5, frameon=False, loc="upper left")
    bx.set_title("問いの語から、本文の語は何番目に来るか", fontsize=10)
    fig.suptitle("人が付けた言い換えの対で数え直す（語板の属性の近さ、run130）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
