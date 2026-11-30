"""I49zzzt（段 3）の図: 木で引く。左 = 道案内（正解の章が 4 位以内に来る割合。節の持ち方ごと）、右 = 降りて引いた時の行の当たりと、比べた数。

python tools/fig_i49zzzt_tree.py [--numbers docs/numbers/i49zzzt.json] [--out docs/images/i49zzzt_tree.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KEY = "run119_木で引く"
COL = {"木・数え": "#3a3a3a", "木・行の鍵の和・1024 次元": "#9db7d5", "木・2 つ組の波の和・1024 次元": "#4878a8",
       "木・行の鍵の和・4096 次元": "#b9add6", "木・2 つ組の波の和・4096 次元": "#5b4a8a"}
SHORT = {"木・数え": "数え", "木・行の鍵の和・1024 次元": "行の鍵の和\n1024", "木・2 つ組の波の和・1024 次元": "2 つ組の波の和\n1024",
         "木・行の鍵の和・4096 次元": "行の鍵の和\n4096", "木・2 つ組の波の和・4096 次元": "2 つ組の波の和\n4096"}


def blocks(d, d0, out):
    """run120: 章の代わりに、決まった数の行ごとの束を節にした時の、行の当たりと比べた数。灰色の × は run119 の章の節（波、本の段で絞らない）。"""
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    style = {("木・数え", 1024): ("#3a3a3a", "--", "数えの節・8 行ごとの束"), ("木・数え", 4096): ("#3a3a3a", "-", "数えの節・32 行ごとの束"),
             ("木・2 つ組の波の和", 1024): ("#4878a8", "-", "波の節 1024 次元・8 行ごとの束"), ("木・2 つ組の波の和", 4096): ("#5b4a8a", "-", "波の節 4096 次元・32 行ごとの束")}
    for x in d["束"]:
        st = style.get((x["節"], x["次元"]))
        if st:
            ax.plot([r["一問あたりの比べた数"] for r in x["降りて引く"]], [r["全体"]["一位"] for r in x["降りて引く"]], marker="o", color=st[0], ls=st[1], label=st[2])
    for r in d0["降りて引く"]:
        if r["幅"].startswith(f"本 {d0['本の数']}・") and "2 つ組の波の和" in r["節"]:
            ax.scatter([r["一問あたりの比べた数"]], [r["全体"]["一位"]], marker="x", s=70, color="gray", zorder=3)
            ax.annotate("章を丸ごと 1 本の波に\n（" + r["節"].split("・")[-1] + "）", (r["一問あたりの比べた数"], r["全体"]["一位"]), textcoords="offset points", xytext=(10, -4), fontsize=8, color="gray")
    flat = next(r for r in d0["降りて引く"] if r["節"] == "木・数え" and r["幅"].startswith("平ら"))
    ax.axhline(flat["全体"]["一位"], color="gray", ls=":", lw=1)
    ax.text(205, flat["全体"]["一位"] + 0.006, f"平らな検索（全部の {d['行の合計']:,} 行と比べる）", fontsize=8, color="gray")
    ax.set_xlim(200, 1000)
    ax.set_ylim(0.58, 0.88)
    ax.set_xlabel("1 問あたりの比べた数（節と行）")
    ax.set_ylabel("行の当たり（1 位）")
    ax.set_title("波 1 本に入れる数を抑えて束ねた時（次元の 4 分の 1 ほどまで）", fontsize=10.5)
    ax.legend(fontsize=8.5, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(out, dpi=170)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzt.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzt_tree.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    allnum = json.load(open(a.numbers, encoding="utf-8"))
    d = allnum[KEY]
    if "run120_束の節" in allnum:
        blocks(allnum["run120_束の節"], d, a.out.replace(".png", "_blocks.png"))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.4, 4.8), gridspec_kw=dict(width_ratios=[1.15, 1]))
    real = {r["節"]: r for r in d["道案内"] if r["ずらし"] == 0}
    null = {r["節"]: r for r in d["道案内"] if r["ずらし"] != 0}
    for i, k in enumerate(COL):
        for j, (band, hatch) in enumerate((("全体", None), ("1 行だけ", "//"))):
            src = real[k]["全体"] if band == "全体" else real[k]["帯ごと"][band]
            nul = null[k]["全体"] if band == "全体" else null[k]["帯ごと"][band]
            x = i + (j - 0.5) * 0.38
            ax.bar(x, src["章が四位以内"], width=0.36, color=COL[k], hatch=hatch, edgecolor="white")
            ax.text(x, src["章が四位以内"] + 0.015, f"{src['章が四位以内']:.2f}", ha="center", fontsize=8)
            ax.plot([x - 0.18, x + 0.18], [nul["章が四位以内"]] * 2, color="#c0504d", lw=1.6)
    ax.set_xticks(range(len(COL)))
    ax.set_xticklabels([SHORT[k] for k in COL], fontsize=8.5)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel(f"正解の章が 4 位以内に来る割合（章は {d['章の数']} 個）")
    ax.set_title("道案内: 章の節だけで、正解の章に当たりが付くか\n（無地 = 全部の問い、斜線 = 正解が 1 行だけの問い、赤線 = 問いをずらした時）", fontsize=10)
    for k in ("木・数え", "木・2 つ組の波の和・1024 次元", "木・2 つ組の波の和・4096 次元"):
        rs = [r for r in d["降りて引く"] if r["節"] == k and not r["幅"].startswith("平ら")]
        skip = [r for r in rs if r["幅"].startswith(f"本 {d['本の数']}・")]          # 本の段を飛ばした形（本を全部残す）は、白抜きで別に置く
        rs = sorted((r for r in rs if r not in skip), key=lambda r: r["一問あたりの比べた数"])
        bx.plot([r["一問あたりの比べた数"] for r in rs], [r["全体"]["一位"] for r in rs], marker="o", color=COL[k], label=SHORT[k].replace("\n", "・"))
        bx.scatter([r["一問あたりの比べた数"] for r in skip], [r["全体"]["一位"] for r in skip], s=70, facecolors="white", edgecolors=COL[k], linewidths=1.6, zorder=3)
    flat = next(r for r in d["降りて引く"] if r["節"] == "木・数え" and r["幅"].startswith("平ら"))
    bx.axhline(flat["全体"]["一位"], color="gray", ls=":", lw=1)
    bx.text(88, flat["全体"]["一位"] + 0.012, f"平らな検索（全部の {d['行の合計']:,} 行と比べる）", fontsize=8, color="gray")
    bx.set_xscale("log")
    bx.set_xticks([100, 200, 400, 800])
    bx.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    bx.set_xticklabels(["100", "200", "400", "800"])
    bx.set_xlim(70, 900)
    bx.set_ylim(0.3, 0.95)
    bx.set_xlabel("1 問あたりの比べた数（節と行）")
    bx.set_ylabel("行の当たり（1 位）")
    bx.set_title("降りて引く: 幅を広げた時の、行の当たり\n（白抜き = 本の段で絞らず、章を 8 個残した時）", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
