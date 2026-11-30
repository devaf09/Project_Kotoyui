"""I49zzzt（run124）の図: 束 1 つに入れる数を、次元の 0.25・1・4 倍に変えた時の、道案内（束が 1 位・8 位以内）と、降りて引いた行の当たり。

python tools/fig_i49zzzt_shares.py [--numbers docs/numbers/i49zzzt.json] [--out docs/images/i49zzzt_shares.png]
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
COL = {"木・数え（葉は波）": "#3a3a3a", "木・2 つ組の波の和": "#4878a8"}
LAB = {"木・数え（葉は波）": "数えの節", "木・2 つ組の波の和": "波の節"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzt.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzt_shares.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run124_入れる数"]
    shares = sorted({x["入れる割合"] for x in d["束"]})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.8, 4.5))
    for node, c in COL.items():
        xs = [next(x for x in d["束"] if x["節"] == node and x["入れる割合"] == s) for s in shares]
        ax.plot(range(len(shares)), [x["道案内"]["章が一位"] for x in xs], marker="o", color=c, label=f"{LAB[node]}・束が 1 位")
        ax.plot(range(len(shares)), [x["道案内"]["章が八位以内"] for x in xs], marker="o", mfc="white", ls="--", color=c, label=f"{LAB[node]}・束が 8 位以内")
        bx.plot(range(len(shares)), [x["降りて引く"][-1]["全体"]["一位"] for x in xs], marker="o", color=c, label=LAB[node])
        for i, x in enumerate(xs):
            bx.annotate(f"{x['降りて引く'][-1]['一問あたりの比べた数']:,.0f}", (i, x["降りて引く"][-1]["全体"]["一位"]), textcoords="offset points", xytext=(0, 7 if node.startswith("木・数") else -14), ha="center", fontsize=8, color=c)
    labels = [f"次元の {s:g} 倍\n（{next(x for x in d['束'] if x['入れる割合'] == s)['束の行の数']} 行ごと）" for s in shares]
    for z in (ax, bx):
        z.set_xticks(range(len(shares)))
        z.set_xticklabels(labels, fontsize=9)
        z.set_xlim(-0.35, len(shares) - 0.65)
        z.set_xlabel("束 1 つに入れる文字 2 つ組の数")
    ax.set_ylim(0.3, 1.02)
    ax.set_ylabel("割合")
    ax.set_title("道案内: 正解の行を持つ束が上に来る割合", fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="lower left")
    bx.axhline(d["平らな波"]["一位"], color="gray", ls=":", lw=1)
    bx.text(-0.3, 0.865, "点線 = 平らな波（全部の行と比べる）", fontsize=8, color="gray")
    bx.set_ylim(0.3, 0.9)
    bx.set_ylabel("行の当たり（1 位）")
    bx.set_title("降りて引いた時（小さい数字 = 1 問あたりの比べた数）", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="lower left")
    fig.suptitle(f"波 1 本に入れる数を増やすと（20 冊・{d['行の合計']:,} 行・{d['次元']} 次元）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
