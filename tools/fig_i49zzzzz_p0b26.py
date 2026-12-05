"""I49zzzzz P0-B の続きの図（掲示板 #314・#316、固定点 #317）: 4 文 × 2 候補で、111 節の抜き出し器 B が着いた節の頭と、外側の読み取り。

python tools/fig_i49zzzzz_p0b26.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b26.png]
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
KEY = "P0-B_候補から掛かる先の節の頭を引く（#314・#316）"
SN = {"S1": "S1 原文", "S2": "S2 名の交換", "S3": "S3 節の順を逆", "S4": "S4 交換・逆"}
COL = {"問いの述語": "#5b4a8a", "もう一方の述語": "#c9a04a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b26.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    N = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["文"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for r, s in enumerate(N):
        x = N[s]
        for c, (cand, q) in enumerate(x["照会"].items()):
            ax.add_patch(plt.Rectangle((c, -r - 1), 1, 1, color=COL.get(q["節の頭"], "#dddddd"), alpha=0.85))
            ax.text(c + 0.5, -r - 0.5, f"{q['節の頭']}\n節の順 {q['節の順']}", ha="center", va="center", fontsize=9, color="white")
        mark = "合う" if x["合う"] else "合わない"
        ax.text(2.1, -r - 0.5, f"読み取り: {x['外側の読み取り']}（正答 {x['事前の正答']}、{mark}）", va="center", fontsize=9)
    ax.set_xlim(0, 4.3)
    ax.set_ylim(-len(N), 0)
    ax.set_xticks([0.5, 1.5])
    ax.set_xticklabels(list(next(iter(N.values()))["照会"]))
    ax.xaxis.tick_top()
    ax.set_yticks([-r - 0.5 for r in range(len(N))])
    ax.set_yticklabels([SN.get(s, s) for s in N])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("節の順を逆にした文では 2 候補が別の述語に着き正答。原文と交換では問いの述語が節の頭に成らず、両方がもう一方の述語に着いて保留", fontsize=9, pad=24)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
