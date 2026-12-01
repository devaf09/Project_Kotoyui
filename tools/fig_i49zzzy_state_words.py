"""I49zzzy の図: 状態の言い換えを、文字ではなく語で読めるか（run144）。

評価の表ごとに 1 枚。読み方ごとの当たり（評価の文の題材を学びから抜く、元の例だけ）。棒 = 当て方 2 つ。ひし形 = 確かめの世界（学びの印を並べ替えた時）の当たり。

python tools/fig_i49zzzy_state_words.py [--numbers docs/numbers/i49zzzy_state_words.json] [--out docs/images/i49zzzy_state_words.png]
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
KEY = "run144_状態を語で読む"
CUT, TRAIN = "評価の文の題材を抜く", "元の例だけ"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzy_state_words.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzy_state_words.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))[KEY]["評価の表ごと"]
    fig, axes = plt.subplots(1, len(d), figsize=(7.2 * len(d), 5.0))
    cols = {"一番近い行": "#7d6fb0", "群の真ん中": "#3b2f63"}
    for ax, (tb, t) in zip(axes, d.items()):
        rs = [r for r in t["まとめ"] if r["切り方"] == CUT and r["学び"] == TRAIN]
        reads = list(dict.fromkeys(r["読み方"] for r in rs))
        n = t["評価の文"]
        for i, rd in enumerate(reads):
            for j, m in enumerate(cols):
                r = [x for x in rs if x["読み方"] == rd and x["当て方"] == m][0]
                x = i + (j - 0.5) * 0.38
                ax.bar(x, r["当たり"], 0.36, color=cols[m], label=m if i == 0 else None)
                ax.text(x, max(r["当たり"], r["確かめの世界の当たり"]) + 0.35, str(r["当たり"]), ha="center", fontsize=9)
                ax.scatter([x], [r["確かめの世界の当たり"]], marker="D", s=26, color="#d9822b", zorder=3, label="確かめの世界（印を並べ替え）" if i == 0 and j == 0 else None)
        ax.axhline(n, color="gray", lw=0.8, ls=":")
        ax.set_xticks(range(len(reads)))
        ax.set_xticklabels([r.replace("見出し語・", "見出し語\n").replace("属性を入れ替えた", "属性を\n入れ替えた").replace("文字の数え", "文字の\n数え").replace("用言と付く語", "用言と\n付く語").replace("題材の語を除く", "題材の語\nを除く") for r in reads], fontsize=8.5)
        ax.set_ylim(0, n * 1.25)
        ax.set_yticks(range(0, n + 1, 3))
        ax.set_ylabel(f"当たり（{n} 文中）")
        ax.set_title(f"評価の表: {tb.split('_')[0]}（{n} 文）", fontsize=10)
        ax.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=3)
    fig.suptitle("状態の言い換えを語で読む（評価の文の題材は学びから抜く。学びは元の例 36 文。run144）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
