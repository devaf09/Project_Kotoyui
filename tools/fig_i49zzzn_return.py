"""I49zzzn 段 2 の図: 人が話した話し合いで、戻った話題を場面の単位で見分ける（run132）。読み方ごとの一位の当たりを、確かめの世界・当てずっぽう・文を見ない比べ役と並べる。

python tools/fig_i49zzzn_return.py [--numbers docs/numbers/i49zzzn_return.json] [--out docs/images/i49zzzn_return.png]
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
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzn_return.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzn_return.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run132_戻った話題を見分ける"]
    rs = d["読み方ごと"]
    names = [r["読み方"].replace("文字の数え・珍しさ・手掛かり ", "珍しさ\n").replace("文字の数え・手掛かり ", "数え\n") for r in rs]
    xs = range(len(rs))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.7))
    ax.bar([x - 0.2 for x in xs], [r["一位が正解"] for r in rs], 0.4, color="#5b4a8a", label="一位が正解")
    ax.bar([x + 0.2 for x in xs], [r["確かめの世界"] for r in rs], 0.4, color="#c9c9c9", label="確かめの世界（手掛かりを入れ替える）")
    for x, r in zip(xs, rs):
        ax.text(x - 0.2, r["一位が正解"] + 0.008, f"{r['一位が正解']:.2f}", ha="center", fontsize=8)
        ax.text(x + 0.2, max(r["確かめの世界"], d["当てずっぽう"]) + 0.012, f"{r['確かめの世界']:.2f}", ha="center", fontsize=8)
    ax.axhline(d["当てずっぽう"], color="black", lw=1.0, ls="--", label=f"当てずっぽう（{d['当てずっぽう']:.3f}）")
    b2 = d["場所だけの比べ役"]["2 つ前の場面"]["全体"]
    ax.axhline(b2, color="#c0504d", lw=1.0, ls=":", label=f"文を見ずに 2 つ前の場面を選ぶ（{b2:.3f}）")
    ax.set_ylim(0, 0.72)
    ax.set_ylabel("割合")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    ax.set_title(f"過去の場面（真ん中で {d['候補の数の真ん中']:g} 個）から、戻り先を選ぶ（{d['問い']} 問）", fontsize=10)
    bx.bar([x - 0.2 for x in xs], [r["2 択・対 直前の場面"]["当たり"] for r in rs], 0.4, color="#4878a8", label="対 直前の場面")
    bx.bar([x + 0.2 for x in xs], [r["2 択・対 離れた外れの場面"]["当たり"] for r in rs], 0.4, color="#9db7d5", label="対 離れた外れの場面")
    for x, r in zip(xs, rs):
        bx.text(x - 0.2, r["2 択・対 直前の場面"]["当たり"] + 0.008, f"{r['2 択・対 直前の場面']['当たり']:.2f}", ha="center", fontsize=8)
        bx.text(x + 0.2, r["2 択・対 離れた外れの場面"]["当たり"] + 0.008, f"{r['2 択・対 離れた外れの場面']['当たり']:.2f}", ha="center", fontsize=8)
    bx.axhline(0.5, color="black", lw=1.0, ls="--", label="半々")
    bx.set_ylim(0, 1.0)
    bx.legend(fontsize=8.5, frameon=False, loc="upper left", ncol=3)
    bx.set_title("2 択（正解の場面 対 外れの場面）", fontsize=10)
    for z in (ax, bx):
        z.set_xticks(list(xs))
        z.set_xticklabels(names, fontsize=8)
    fig.suptitle(f"人が話した話し合いで、戻った話題を場面の単位で見分ける（Kyutech 2015DM、{d['対話']} 対話、run132）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
