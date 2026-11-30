"""I49zzzt（段 5）の図: 冊数を 5 → 20 に増やした時、比べた行の割合と、平らな検索との当たりの差（1 位）。

python tools/fig_i49zzzt_scale.py [--numbers docs/numbers/i49zzzt.json] [--out docs/images/i49zzzt_scale.png]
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


def chapter_points(tree, node, all_books=True):
    """章の節で降りた時の（比べた割合 %, 平らとの差）。all_books: 本の段で絞らない幅だけ。"""
    n = tree["行の合計"]
    flat = next(r for r in tree["降りて引く"] if r["節"] == node and r["幅"].startswith("平ら"))["全体"]["一位"]
    rs = [r for r in tree["降りて引く"] if r["節"] == node and not r["幅"].startswith("平ら") and (r["幅"].startswith(f"本 {tree['本の数']}・") == all_books)]
    return sorted((100 * r["一問あたりの比べた数"] / n, r["全体"]["一位"] - flat) for r in rs)


def block_points(blocks, flat_tree, node, flat_node, dims=1024):
    n = blocks["行の合計"]
    flat = next(r for r in flat_tree["降りて引く"] if r["節"] == flat_node and r["幅"].startswith("平ら"))["全体"]["一位"]
    x = next(b for b in blocks["束"] if b["節"] == node and b["次元"] == dims)
    return sorted((100 * r["一問あたりの比べた数"] / n, r["全体"]["一位"] - flat) for r in x["降りて引く"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzt.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzt_scale.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    t5, b5, t20, b20 = d["run119_木で引く"], d["run120_束の節"], d["run123_20冊"]["木"], d["run123_20冊"]["束"]
    wave = "木・2 つ組の波の和・1024 次元"
    fig, ax = plt.subplots(figsize=(8.2, 4.9))
    series = [("数えの節（章）", "#3a3a3a", chapter_points(t5, "木・数え", False) + chapter_points(t5, "木・数え"), chapter_points(t20, "木・数え")),
              ("波の節（章を丸ごと）", "#c0504d", chapter_points(t5, wave), chapter_points(t20, wave)),
              ("波の節（8 行ごとの束）", "#4878a8", block_points(b5, t5, "木・2 つ組の波の和", wave), block_points(b20, t20, "木・2 つ組の波の和", wave))]
    for name, c, p5, p20 in series:
        p5 = sorted(p5)
        ax.plot([x for x, _ in p5], [y for _, y in p5], marker="o", mfc="white", color=c, ls="--", label=f"{name}・5 冊")
        ax.plot([x for x, _ in p20], [y for _, y in p20], marker="o", color=c, label=f"{name}・20 冊")
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.text(1.05, 0.008, "平らな検索（全部の行と比べる）と同じ", fontsize=8, color="gray")
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10, 20, 40])
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlim(1, 45)
    ax.set_xlabel("1 問あたりに比べた数 ÷ 行の合計（5 冊 = 2,722 行、20 冊 = 12,039 行）")
    ax.set_ylabel("行の当たり（1 位）の、平らな検索との差")
    ax.set_title("冊数を増やした時: 比べる割合と、当たりの落ち方（1024 次元）", fontsize=10.5)
    ax.legend(fontsize=8.5, frameon=False, loc="lower right", ncol=1)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
