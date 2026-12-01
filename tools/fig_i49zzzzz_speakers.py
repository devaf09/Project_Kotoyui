"""I49zzzzz 段 6 の図: 同じ呼び名を 2 人が別々の意味で説明した時、話者を区別して使えるか（run162）。

甲か乙が言う 16 会話で使った対応（本人の対応・他人の対応・置き換えなし）と、第三者が言う 8 会話で対応を借りた数を、読み方ごとに並べる。

python tools/fig_i49zzzzz_speakers.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_speakers.png]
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
MODES = (("同じ話者に限る", "同じ話者に限る（今の方式）"), ("話者を見ない", "話者を見ない"), ("参照（対応を話者ごとに渡す）", "（参照）対応を話者ごとに渡す"))
PARTS = (("本人の対応", "#5b4a8a"), ("他人の対応", "#c4605a"), ("別の物", "#d9a441"), ("置き換えなし", "#d9d9d9"))
THIRD = (("借りた（甲か乙の対応）", "#c4605a", "他人の対応を借りた"), ("別の物", "#d9a441", "別の物"), ("置き換えなし", "#d9d9d9", "置き換えなし"))


def bars(ax, rows, parts):
    for i, (lab, c) in enumerate(rows):
        x = 0
        for key, col, *_ in parts:
            v = c.get(key, 0)
            ax.barh(i, v, left=x, color=col, edgecolor="white")
            if v:
                ax.text(x + v / 2, i, str(v), ha="center", va="center", fontsize=9, color="white" if col != "#d9d9d9" else "#333333")
            x += v
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([lab for lab, _ in rows], fontsize=9)
    ax.invert_yaxis()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_speakers.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    m = json.load(open(a.numbers, encoding="utf-8"))["run162"]["読み方ごと"]
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 3.4), sharey=True)
    bars(axes[0], [(lab, m[k]["甲か乙が言う版"]["使った対応"]) for k, lab in MODES], PARTS)
    axes[0].set_xlim(0, 16)
    axes[0].set_xlabel("説明した本人（甲か乙）が言う 16 会話")
    axes[0].set_title("本人が言った時: 本人の対応を使えたか", fontsize=10)
    bars(axes[1], [(lab, m[k]["第三者が言う版"]["使った対応"]) for k, lab in MODES], THIRD)
    axes[1].set_xlim(0, 8)
    axes[1].set_xlabel("説明していない第三者が言う 8 会話")
    axes[1].set_title("第三者が言った時: 誰かの対応を借りてしまうか", fontsize=10)
    hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in PARTS]
    fig.legend(hs, ["本人の対応", "他人の対応（借りた）", "別の物", "置き換えなし"], fontsize=8.5, frameon=False, loc="lower center", ncol=4)
    fig.suptitle("run162: 同じ呼び名を 2 人が別々の物の意味で説明した後、最後の話者だけを替える（新しい 4 場面、一度だけ）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.08, 1, 0.93))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
