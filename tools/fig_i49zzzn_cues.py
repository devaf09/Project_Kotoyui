"""I49zzzn 段 4 の図: 人の話し合いの切れ目を、文字の重なり以外の手掛かりで分けられる割合（run134）。段 3（run133）の文字の重なりも並べる。

python tools/fig_i49zzzn_cues.py [--numbers docs/numbers/i49zzzn_return.json] [--out docs/images/i49zzzn_cues.png]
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
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzn_cues.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    n = json.load(open(a.numbers, encoding="utf-8"))
    d, prev = n["run134_他の手掛かり"], n["run133_戻りか新しいか_切れ目"]
    nov, ed, sp = d["新しさの量"], d["頭と終わりの文字"], d["話し手の交代"]
    rows = [(f"文字の重なり\n前後 {r['読み方'].split('前後 ')[1]}", r["切れ目と途中を分けられる割合"], "#9a9a9a") for r in prev["切れ目"][:3]]
    rows += [(f"新しさの量\n後の {r['後の発話']} 発話", r["分けられる割合"], "#5b4a8a") for r in nov["切れ目"]]
    rows += [(k.replace("の 2 文字", "\nの 2 文字").replace("両方", "頭と終わり\nの両方"), v["分けられる割合"], "#4878a8") for k, v in ed.items()]
    rows += [("話し手の\n交代", sp["分けられる割合"], "#c0504d")]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.0, 4.7), gridspec_kw=dict(width_ratios=[2.2, 1]))
    for i, (nm, v, col) in enumerate(rows):
        ax.bar(i, v, 0.62, color=col)
        ax.text(i, v + 0.008, f"{v:.2f}", ha="center", fontsize=8)
    ax.axhline(0.5, color="black", lw=1.0, ls="--", label="半々")
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([r[0] for r in rows], fontsize=7.5)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("分けられる割合")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    ax.set_title(f"場面の切れ目（{sp['切れ目']}）と途中（{sp['途中']}）", fontsize=10)
    r2 = nov["新しい話題"]
    xs = range(len(r2))
    bx.bar([x - 0.2 for x in xs], [r["分けられる割合"] for r in r2], 0.4, color="#5b4a8a", label="新しさの量")
    bx.bar([x + 0.2 for x in xs], [r["位置だけ（前ほど新しいと見る）"] for r in r2], 0.4, color="#c9c9c9", label="発話の位置だけ")
    for x, r in zip(xs, r2):
        bx.text(x - 0.2, r["分けられる割合"] + 0.008, f"{r['分けられる割合']:.2f}", ha="center", fontsize=8)
        bx.text(x + 0.2, r["位置だけ（前ほど新しいと見る）"] + 0.008, f"{r['位置だけ（前ほど新しいと見る）']:.2f}", ha="center", fontsize=8)
    bx.axhline(0.5, color="black", lw=1.0, ls="--")
    bx.set_xticks(list(xs))
    bx.set_xticklabels([f"後の {r['後の発話']} 発話" for r in r2], fontsize=8.5)
    bx.set_ylim(0, 1.0)
    bx.legend(fontsize=8.5, frameon=False, loc="upper left")
    bx.set_title(f"新しい話題（{r2[0]['新しい話題']}）と戻り（{r2[0]['戻り']}）", fontsize=10)
    fig.suptitle("人の話し合いの切れ目・新しい話題を、文字の重なり以外で拾えるか（Kyutech 2015DM、run134）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
