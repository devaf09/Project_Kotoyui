"""I49zzzzz 段 6 の図: 説明の発言を会話の中から見付ける（run160 の開発、run161）。

呼び名を再使用する 8 会話で、本物の説明から意図どおりの対応を作れた数と、単なる言及から誤って対応を作った数を、読み方ごとに並べる。

python tools/fig_i49zzzzz_find_note.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_find_note.png]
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
MODES = (("最近の該当発言", "基準: 最近の該当発言"), ("教わった動作の文ではない発言", "見分け 1: 教わった動作の文を外す"), ("見本と同じ係り受けの道", "見分け 2: 見本と同じ係り受けの形（主）"))
BARS = (("説明と言及", "本物の説明から意図どおりの物", "本物の説明から正しい対応（説明と言及）", "#5b4a8a"),
        ("説明と言及", "単なる言及から対応を作った", "言及から誤った対応（説明と言及）", "#d9a441"),
        ("言及だけ", "単なる言及から対応を作った", "言及から誤った対応（言及だけ）", "#c4605a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_find_note.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.2), sharey=True)
    for ax, key, title in ((axes[0], "run160_開発", "run160（開発。既に見た 8 組）"), (axes[1], "run161", "run161（新しい 8 組、一度だけ）")):
        m = d[key]["読み方ごと"]
        for j, (cond, name, lab, col) in enumerate(BARS):
            ys = [m[k][cond]["呼び名を再使用する版"][name] for k, _ in MODES]
            xs = [i + (j - 1) * 0.26 for i in range(len(MODES))]
            ax.bar(xs, ys, width=0.24, color=col, label=lab)
            for x, y in zip(xs, ys):
                ax.text(x, y + 0.12, str(y), ha="center", fontsize=9)
        ax.set_xticks(range(len(MODES)))
        ax.set_xticklabels([lab.replace(": ", ":\n") for _, lab in MODES], fontsize=8.5)
        ax.set_ylim(0, 8.8)
        ax.set_title(title, fontsize=10)
    axes[0].set_ylabel("呼び名を再使用する 8 会話の内")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8.5, frameon=False, loc="lower center", ncol=3)
    fig.suptitle("説明の発言を会話の中から自分で見付ける: 正しく拾えた数（高い方が良い）と、言及から誤って覚えた数（低い方が良い）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
