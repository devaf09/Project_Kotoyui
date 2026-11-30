"""I49zzzp（run101）の図（横軸の「近い行」は一番近い行、「真ん中」は群の真ん中）: 文の見方（文字 2 つ組、語の全部、働きの語だけ、内容語だけ）ごとの、状態の当たりと、対の両方当たり。

python tools/fig_i49zzzp_views.py [--numbers docs/numbers/i49zzzp_views.json] [--out docs/images/i49zzzp_views.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzp_views.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzp_views.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    V = d["見方ごと"]
    names = [f"{v}\n{m}" for v in V for m in V[v]]
    names = [n.replace("文字 2 つ組", "文字\n2 つ組").replace("働きの語だけ", "働きの\n語だけ").replace("内容語だけ", "内容語\nだけ").replace("語の全部", "語の\n全部").replace("一番近い行", "近い行").replace("群の真ん中", "真ん中") for n in names]
    cells = [V[v][m] for v in V for m in V[v]]
    x = np.arange(len(names))
    w = 0.38
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.9))
    for ax, key, line, title, top in ((axs[0], "作業の状態の当たり", d["一番多い状態を答える線"]["作業の状態"], "作業の状態の当たり（210 行）", 1),
                                      (axs[1], "移動の状態の当たり", d["一番多い状態を答える線"]["移動の状態"], "移動の状態の当たり（210 行）", 1),
                                      (axs[2], "両方当たり", None, "対の両方当たり（12 対。人の印は 12）", 12)):
        ax.bar(x - w / 2, [c["本番"][key] for c in cells], w, color="#1f77b4" if top == 1 else "#2ca02c", label="本番")
        ax.bar(x + w / 2, [c["確かめの世界"][key] for c in cells], w, color="#c9c9c9", label="確かめの世界")
        if line:
            ax.axhline(line, color="#d62728", ls="--", lw=1, label="一番多い状態を答えるだけの線")
        ax.set_xticks(x)
        ax.set_xticklabels(names, fontsize=7.5)
        ax.set_ylim(0, top)
        ax.set_title(title, fontsize=10)
        ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    fig.suptitle("文の見方を替えても、文字 2 つ組をはっきり超える物は無い（v3。対は 12 しか無いので、2 対ほどの差は読まない）", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
