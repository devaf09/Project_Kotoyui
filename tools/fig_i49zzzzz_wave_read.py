"""I49zzzzz 段 7 の段 0 の図: 正しい経験を渡したまま、話者と呼び名を波で結んで読み出す（run163、run162 の 24 会話。開発）。

左: 本人（甲か乙）が言う 16 会話で使った対応と、第三者が言う 8 会話で借りた数を、読み方ごとに並べる。
右: 波で読み出す時の、行ごとの点差の大きさ（|甲の物の点 − 乙の物の点|）。本人の版と第三者の版を分けて並べる。

python tools/fig_i49zzzzz_wave_read.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_wave_read.png]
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
MODES = (("同じ話者に限る", "同じ話者に限る（分岐あり）"), ("話者を見ない", "話者を見ない"), ("波で読み出す（話者と呼び名を結ぶ）", "波で読み出す（分岐なし）"), ("対照: 波と経験の物を入れ替える", "対照: 波の物を入れ替え"),
         ("波で読み出す・境目 (a)", "波・境目 (a)"), ("対照: 入れ替え・境目 (a)", "対照・境目 (a)"))
PARTS = (("本人の対応", "#5b4a8a"), ("他人の対応", "#c4605a"), ("置き換えなし", "#d9d9d9"))
THIRD = (("借りた（甲か乙の対応）", "#c4605a"), ("置き換えなし", "#d9d9d9"))


def bars(ax, rows, parts, n):
    for i, (lab, c) in enumerate(rows):
        x = 0
        for key, col in parts:
            v = c.get(key, 0)
            ax.barh(i, v, left=x, color=col, edgecolor="white")
            if v:
                ax.text(x + v / 2, i, str(v), ha="center", va="center", fontsize=9, color="white" if col != "#d9d9d9" else "#333333")
            x += v
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([lab for lab, _ in rows], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_wave_read.png"))
    ap.add_argument("--run", default="run163")
    ap.add_argument("--title", default="run163（段 0、開発）: 正しい経験を渡したまま、話者限定の分岐を外して波で読み出す（run162 の 4 場面・24 会話）")
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[a.run]
    m = run["読み方ごと"]
    modes = [(k, lab) for k, lab in MODES if k in m]
    fig = plt.figure(figsize=(13.2, 4.2 + 0.35 * (len(modes) - 4)))
    g = fig.add_gridspec(2, 2, width_ratios=(1.55, 1), hspace=0.7, wspace=0.28)
    a1, a2, a3 = fig.add_subplot(g[0, 0]), fig.add_subplot(g[1, 0]), fig.add_subplot(g[:, 1])
    bars(a1, [(lab, m[k]["甲か乙が言う版"]["使った対応"]) for k, lab in modes], PARTS, 16)
    a1.set_title("本人（甲か乙）が言う 16 会話: 使った対応", fontsize=10)
    bars(a2, [(lab, m[k]["第三者が言う版"]["使った対応"]) for k, lab in modes], THIRD, 8)
    a2.set_title("説明していない第三者が言う 8 会話: 誰かの対応を借りたか", fontsize=10)
    hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in PARTS]
    a2.legend(hs, ["本人の対応", "他人の対応（借りた）", "置き換えなし"], fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=3)
    rows = run["行ごとの点差（甲 − 乙）"]
    own = sorted(abs(r["波"]) for r in rows if r["役"] in ("甲", "乙") and r["波"] is not None)
    th = sorted(abs(r["波"]) for r in rows if r["役"] not in ("甲", "乙") and r["波"] is not None)
    a3.scatter([0] * len(own), own, color="#5b4a8a", s=26, label=f"本人が言う版（{len(own)}）", zorder=3)
    a3.scatter([1] * len(th), th, color="#c4605a", s=26, label=f"第三者が言う版（{len(th)}）", zorder=3)
    a3.set_xticks([0, 1])
    a3.set_xticklabels(["本人", "第三者"], fontsize=9)
    a3.set_xlim(-0.6, 1.6)
    a3.set_ylim(0, 1.1)
    a3.set_ylabel("|甲の物の点 − 乙の物の点|", fontsize=9)
    a3.set_title("波で読み出す時の点差の大きさ（境目は置いていない）", fontsize=10)
    a3.text(1, max(th) + 0.05, f"{min(th):.3f}〜{max(th):.3f}", ha="center", fontsize=8.5)
    a3.text(0, min(own) - 0.09, f"{min(own):.3f}〜{max(own):.3f}", ha="center", fontsize=8.5)
    if any("境目 (a)" in k for k in m):
        a3.axhline(0.5, color="#888888", ls="--", lw=1)
        a3.text(-0.55, 0.52, "境目 (a) 0.5（一番大きい点に当てる）", fontsize=8, color="#555555")
        a3.set_title("波で読み出す時の点差の大きさ", fontsize=10)
    a3.grid(axis="y", color="#eeeeee", zorder=0)
    a3.legend(fontsize=8, frameon=False, loc="center right")
    fig.suptitle(a.title, fontsize=10.5)
    fig.subplots_adjust(left=0.17, right=0.98, top=0.86, bottom=0.17)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
