"""I49zzzzz 段 4 の図: 最後の一言だけが違う対（run151）。

左: A 版・B 版の 12 会話での、当たり・誤った対象・保留。右: 両方の版で正解した対の数（6 対中）と、どちらにも合う版で保留できた数（6 会話中）。

python tools/fig_i49zzzzz_pairs.py [--numbers docs/numbers/i49zzzzz_writer_reference.json] [--out docs/images/i49zzzzz_pairs.png]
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
METHODS = (("板・決め手が無ければ保留", "主の板（迷えば保留）"), ("開いている問いの板", "板（新しい問い優先）"), ("直近名", "直近名"), ("直前の対象・新しい方", "run148 新しい方"),
           ("手触り・名前と近くの語", "手触り（会話の中の語の重なり）"), ("属性の近さ", "語板の属性の近さ"), ("属性の近さ・入れ替えの対照", "　同・属性を入れ替えた対照"),
           ("係り受け・生の件数 1 以上", "外の文の係り受けの数え"), ("係り受け・生の件数 1 以上・名詞を入れ替えた対照", "　同・名詞を入れ替えた対照"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_writer_reference.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_pairs.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))["run151"]
    d = run["対ごと"]
    labs = ["人の確かめ役"] + [s for _, s in METHODS]
    hit = [12] + [d[m]["A 版・B 版の会話"]["当たり"] for m, _ in METHODS]
    wrong = [0] + [d[m]["A 版・B 版の会話"]["誤対象"] for m, _ in METHODS]
    hold = [0] + [d[m]["A 版・B 版の会話"]["保留"] for m, _ in METHODS]
    both = [6] + [int(d[m]["両方の版で正解した対"].split(" / ")[0]) for m, _ in METHODS]
    amb = [int(run["確かめ役"]["どちらにも合う版で「決められない」"].split(" / ")[0])] + [int(d[m]["どちらにも合う版で保留できた"].split(" / ")[0]) for m, _ in METHODS]
    y = list(range(len(labs)))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.4), gridspec_kw={"width_ratios": [1.5, 1]}, sharey=True)
    ax = axes[0]
    ax.barh(y, hit, color="#5b4a8a", label="当たり")
    ax.barh(y, wrong, left=hit, color="#c4605b", label="誤った対象")
    ax.barh(y, hold, left=[h + w for h, w in zip(hit, wrong)], color="#d9d9d9", label="保留")
    for yy, h, w, k in zip(y, hit, wrong, hold):
        for x0, v in ((0, h), (h, w), (h + w, k)):
            if v:
                ax.text(x0 + v / 2, yy, str(v), ha="center", va="center", fontsize=8.5, color="white" if x0 + v <= h + w else "#333")
    ax.set_yticks(y)
    ax.set_yticklabels(labs, fontsize=9)
    ax.set_xlim(0, 12)
    ax.set_xlabel("A 版・B 版の 12 会話")
    ax.set_title("最後の一言で対象が決まる 12 会話", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.27), ncol=3)
    ax = axes[1]
    h = 0.38
    ax.barh([v + h / 2 for v in y], both, h, color="#5b4a8a", label="両方の版で正解した対（6 対中）")
    ax.barh([v - h / 2 for v in y], amb, h, color="#9fb8a0", label="どちらにも合う版で保留できた（6 会話中）")
    for yy, b, m in zip(y, both, amb):
        ax.text(b + 0.1, yy + h / 2, str(b), va="center", fontsize=8.5)
        ax.text(m + 0.1, yy - h / 2, str(m), va="center", fontsize=8.5)
    ax.set_xlim(0, 7)
    ax.set_xticks(range(0, 7, 2))
    ax.set_title("対として読めたか", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.31), ncol=1)
    fig.suptitle("run151: 同じ履歴で最後の一言だけを替えた 6 対（新しい書き手、一度だけ）。人は全部読めた。読み方は対を 1 つも取れず、入れ替えの対照が偶然 1 つ", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
