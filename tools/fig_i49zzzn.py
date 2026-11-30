"""I49zzzn（run96）の図: 人が話した話し合い（Kyutech 2015DM）で、続きを文字の重なりで選んだ時の当たり。作った表 v2 での当たりと並べる。

python tools/fig_i49zzzn.py [--numbers docs/numbers/i49zzzn.json] [--out docs/images/i49zzzn.png]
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
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzn.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzn.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    R, A = d["読み方"], d["全部の問い"]
    x = np.arange(len(R))
    fig, ax = plt.subplots(figsize=(11, 4.8))
    w = 0.2
    ax.bar(x - 1.5 * w, A["本番"]["続く"], w, color="#9ecae1", label=f"続く（{A['条件ごとの問'][2]} 問）")
    ax.bar(x - 0.5 * w, A["本番"]["戻る"], w, color="#2ca02c", label=f"戻る（{A['条件ごとの問'][0]} 問）")
    ax.bar(x + 0.5 * w, A["確かめの世界"]["戻る"], w, color="#bbbbbb", label="戻る・確かめの世界（候補を入れ替え）")
    v2 = d["比べ_作った表v2の全体"]
    ax.bar(x + 1.5 * w, [v2.get(r, 0) for r in R], w, color="#f4a3a3", label="比べ: 作った表 v2 の全体（91 節）")
    ax.axhline(0.5, color="k", lw=0.6, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels(R, fontsize=9)
    ax.set_ylim(0, 1.2)
    ax.set_yticks([0, .25, .5, .75, 1])
    ax.set_ylabel("当たり（点線は当てずっぽう）")
    ax.legend(fontsize=8, ncol=2, loc="upper center")
    ax.set_title("人が話した話し合い: 文字の重なりでは、続きはほぼ選べない（作った表で当たっていたのは、同じ語を繰り返す作りのため）", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
