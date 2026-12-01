"""I49zzzn 段 3 の図: 人の話し合いで、戻りと新しい話題、場面の切れ目と途中を、近さの大きさで分けられる割合（run133）。

python tools/fig_i49zzzn_kind.py [--numbers docs/numbers/i49zzzn_return.json] [--out docs/images/i49zzzn_kind.png]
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
short = lambda s: s.replace("文字の数え・珍しさ・", "珍しさ\n").replace("文字の数え・", "数え\n").replace("手掛かり ", "").replace("前後 ", "前後 ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzn_return.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzn_kind.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run133_戻りか新しいか_切れ目"]
    k, b = d["戻りか新しいか"], d["切れ目"]
    rs = k["読み方ごと"]
    xs = range(len(rs))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.6))
    ax.bar([x - 0.2 for x in xs], [r["戻りと新しい話題を分けられる割合"] for r in rs], 0.4, color="#5b4a8a", label="本番")
    ax.bar([x + 0.2 for x in xs], [r["確かめの世界"] for r in rs], 0.4, color="#c9c9c9", label="確かめの世界（手掛かりを入れ替える）")
    for x, r in zip(xs, rs):
        ax.text(x - 0.2, r["戻りと新しい話題を分けられる割合"] + 0.008, f"{r['戻りと新しい話題を分けられる割合']:.2f}", ha="center", fontsize=8)
        ax.text(x + 0.2, r["確かめの世界"] + 0.008, f"{r['確かめの世界']:.2f}", ha="center", fontsize=8)
    ax.axhline(k["過去の場面の数だけで分ける"], color="#c0504d", lw=1.0, ls=":", label=f"文を見ず、過去の場面の数だけで分ける（{k['過去の場面の数だけで分ける']:.2f}）")
    ax.set_title(f"戻り（{k['戻り']}）と新しい話題（{k['新しい話題']}）を分けられる割合", fontsize=10)
    ys = range(len(b))
    bx.bar(list(ys), [r["切れ目と途中を分けられる割合"] for r in b], 0.55, color="#4878a8")
    for y, r in zip(ys, b):
        bx.text(y, r["切れ目と途中を分けられる割合"] + 0.008, f"{r['切れ目と途中を分けられる割合']:.2f}", ha="center", fontsize=8)
    bx.set_title(f"場面の切れ目（約 {b[0]['切れ目']}）と途中（約 {b[0]['場面の途中']}）を分けられる割合", fontsize=10)
    for z, names in ((ax, [short(r["読み方"]) for r in rs]), (bx, [short(r["読み方"]) for r in b])):
        z.axhline(0.5, color="black", lw=1.0, ls="--", label="半々")
        z.set_ylim(0, 1.22)
        z.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        z.set_xticks(range(len(names)))
        z.set_xticklabels(names, fontsize=8)
    ax.set_ylabel("割合")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    fig.suptitle("人の話し合いで、近さの大きさから「戻ったか」「切り替わったか」を決められるか（Kyutech 2015DM、run133）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
