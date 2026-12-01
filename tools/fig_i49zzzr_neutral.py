"""I49zzzr の図: 状態を変えない文（相づち・道具に触れるだけの文）を「何も無い」と読めた数（run131）。学びに足す前と後、確かめの世界を並べる。比べ役の作り直し（run135）が数に有れば、それも並べる。

python tools/fig_i49zzzr_neutral.py [--numbers docs/numbers/i49zzzr_neutral.json] [--out docs/images/i49zzzr_neutral.png]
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
NOTHING = "何も無い"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzr_neutral.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzr_neutral.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    allnum = json.load(open(a.numbers, encoding="utf-8"))
    d = allnum["run131_状態を変えない文"]
    ctrl = allnum.get("run135_比べ役_印だけ付け替える", {}).get("比べ役")       # 比べ役の作り直し（run135）。有れば 5 本目に並べる
    methods = list(d["状態が残るか"])
    fig, axes = plt.subplots(1, len(methods), figsize=(13.2, 4.7), sharey=True)
    conds = [("元の例だけ", "状態が残るか", "元の例だけ"), ("状態を変えない\n文を足す", "状態が残るか", "状態を変えない文を足す"),
             ("印を混ぜる・\n元の例だけ", "確かめの世界", "元の例だけ"), ("印を混ぜる・\n足す", "確かめの世界", "状態を変えない文を足す")]
    if ctrl:
        conds.append(("状態の有る文の印を\n付け替える（run135）", "比べ役", None))
    for ax, m in zip(axes, methods):
        for i, (nm, part, key) in enumerate(conds):
            r = ctrl[m]["行ごと"] if part == "比べ役" else d[part][m][key]["行ごと"]
            az, tool = sum(y == NOTHING for y in r[0::2]), sum(y == NOTHING for y in r[1::2])   # 題材ごとに、1 つ目が相づち、2 つ目が道具の文
            col = ("#5b4a8a", "#b9aed6") if part == "状態が残るか" else ("#b5651d", "#e6c39f") if part == "比べ役" else ("#8c8c8c", "#cfcfcf")
            ax.bar(i, az, 0.6, color=col[0], label="相づち" if i == 0 else None)
            ax.bar(i, tool, 0.6, bottom=az, color=col[1], label="道具などに触れる文" if i == 0 else None)
            ax.text(i, az + tool + 0.2, f"{az} + {tool}", ha="center", fontsize=9)
        ax.axhline(len(r), color="gray", lw=0.8, ls=":")
        ax.set_xticks(range(len(conds)))
        ax.set_xticklabels([c[0] for c in conds], fontsize=7.5)
        ax.set_ylim(0, 14.5)
        ax.set_yticks(range(0, 13, 3))
        c = d["元の例への響き"][m]
        ax.set_title(f"当て方: {m}（元の例の当たり {c['足す前']['当たり']} → {c['足した後']['当たり']} / {c['足す前']['行']}）", fontsize=10)
    axes[0].set_ylabel(f"「何も無い」と読めた文（{d['状態を変えない文']} 文中）")
    axes[0].legend(fontsize=8.5, frameon=False, loc="upper left", ncol=2)
    fig.suptitle("状態を変えない文を挟んでも、覚えている状態が残るか（題材を 1 つ抜く、run131・run135）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
