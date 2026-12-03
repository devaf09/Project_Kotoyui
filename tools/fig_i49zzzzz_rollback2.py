"""I49zzzzz 段 9 の続きの図（掲示板 #188、固定点 #189）: 言い直しと再観察の取り違え、再評価 対 競合。

python tools/fig_i49zzzzz_rollback2.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback2.png]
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
KEY = "段9_言い直しと再観察・競合・点差の照合（#188）"
COLS = ("#9a9a9a", "#c9a04a", "#5b4a8a", "#3f8f8a")


def _bars(ax, rows, cols, get, title, top=2):
    for j, c in enumerate(cols):
        vals = [get(k, c) for k, _ in rows]
        w = 0.8 / len(cols)
        xs = [i + (j - (len(cols) - 1) / 2) * w for i in range(len(rows))]
        ax.bar(xs, vals, w * 0.92, color=COLS[j], label=c)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.04, str(v), ha="center", fontsize=8)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([lab for _, lab in rows], fontsize=8)
    ax.set_yticks(range(top + 1))
    ax.set_ylim(0, top + 0.9)
    ax.set_title(title, fontsize=10)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback2.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    c1, c2 = res["検査1"], res["検査2"]
    cols1 = list(next(iter(c1.values())))
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    lab = lambda k: k.replace("・言い直し", "").replace("・再観察", "").replace("・", "\n")
    said = [(k, lab(k).replace("別人", "別人（伝聞）")) for k in c1 if "言い直し" in k]
    seen = [(k, lab(k)) for k in c1 if "再観察" in k]
    _bars(axes[0], said, cols1, lambda k, c: c1[k][c]["再発"], "検査 1: 言い直しを新しい根拠に数えた（再発、2 件中）")
    _bars(axes[1], seen, cols1, lambda k, c: c1[k][c]["取り逃し"], "検査 1: 本当の再観察を捨てた（取り逃し、2 件中）")
    axes[1].legend(fontsize=8, loc="upper right")
    ax = axes[2]
    kinds = list(c2)
    series = (("R 再評価", "訂正と同じ解釈", "R: 訂正と同じ解釈に成った", COLS[0]), ("K 競合", "訂正と同じ解釈", "K: 訂正と同じ解釈に成った", COLS[2]), ("K 競合", "競合の印", "K: 未確認（競合）のまま", COLS[1]))
    for j, (col, key, name, color) in enumerate(series):
        vals = [c2[k][col][key] for k in kinds]
        xs = [i + (j - 1) * 0.27 for i in range(len(kinds))]
        ax.bar(xs, vals, 0.25, color=color, label=name)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.04, str(v), ha="center", fontsize=8)
    ax.set_xticks(range(len(kinds)))
    ax.set_xticklabels([k.replace("・", "\n").replace(" a1 の後に", "\na1 の後に") for k in kinds], fontsize=7.5)
    ax.set_yticks([0, 1, 2])
    ax.set_ylim(0, 3.6)
    ax.set_title("検査 2: 反証と食い違う観察が来た時（2 件中）", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", ncol=1)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("戻した後に届く発話: 言い直しと再観察、再評価と競合（掲示板 #188、固定点 #189。作り物、一度だけ数えた。時刻は参照として渡した）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
