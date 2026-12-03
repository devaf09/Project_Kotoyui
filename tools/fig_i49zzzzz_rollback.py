"""I49zzzzz 段 9 の続きの図（掲示板 #181 の P0-A、固定点 #183）: 反証で誤った訂正を戻す。選ぶ段と戻す段を別々に数えた結果。

python tools/fig_i49zzzzz_rollback.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback.png]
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
KEY = "段9_反証で誤った訂正を戻す（#181 P0-A）"
COMPARE = ("介入なし", "参照", "自分で選ぶ")
KINDS = (("正しいまま", "#c9c4de"), ("救った", "#5b4a8a"), ("保留", "#c9a04a"), ("誤りのまま", "#9a9a9a"), ("壊した", "#b5443a"))
SEL = (("正しい対象", "#5b4a8a"), ("付けない_正しい", "#c9c4de"), ("別の記録", "#b5443a"), ("付けない_逃した", "#9a9a9a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]["世界"]
    worlds = list(run)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), gridspec_kw=dict(width_ratios=[1, 1.9, 1]))
    ax = axes[0]
    bottom = [0] * len(worlds)
    for k, col in SEL:
        vals = [run[w]["選ぶ段"][k] for w in worlds]
        ax.bar(range(len(worlds)), vals, 0.6, bottom=bottom, color=col, label=k.replace("付けない_正しい", "付けないのが正解（別件・引用）").replace("付けない_逃した", "付け損ねた"))
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xticks(range(len(worlds)))
    ax.set_xticklabels([f"{w}\n質問 {run[w]['選ぶ段']['質問']}" for w in worlds], fontsize=7.5)
    ax.set_title("選ぶ段: 後報をどの記録に付けたか（件）", fontsize=10)
    ax.set_ylim(0, 10.5)
    ax.legend(fontsize=7.5, loc="upper right")
    ax = axes[1]
    xs, labs = [], []
    for i, w in enumerate(worlds):
        for j, m in enumerate(COMPARE):
            x = i * 3.6 + j
            xs.append(x)
            labs.append(m)
            b = 0
            for k, col in KINDS:
                v = run[w]["比べ"][m]["集計"][k]
                ax.bar(x, v, 0.85, bottom=b, color=col, label=k if i == 0 and j == 0 else None)
                b += v
        ax.text(i * 3.6 + 1, 4.15, w, ha="center", fontsize=9)
    ax.set_xticks(xs)
    ax.set_xticklabels(labs, fontsize=7, rotation=35, ha="right")
    ax.set_ylim(0, 5.6)
    ax.set_title("戻す段: 4 記録（正しい訂正 2・誤った訂正 2）の行き先", fontsize=10)
    ax.legend(fontsize=7.5, loc="upper center", ncol=5)
    ax = axes[2]
    for j, (key, col, lab) in enumerate((("介入", "#5b4a8a", "戻した数"), ("再度の振り返りで訂正が戻った数", "#b5443a", "振り返りをやり直すと\n訂正がまた入った数"))):
        vals = [run[w]["比べ"][COMPARE[2]][key] for w in worlds]
        ax.bar([i + (j - 0.5) * 0.38 for i in range(len(worlds))], vals, 0.36, color=col, label=lab)
    ax.set_xticks(range(len(worlds)))
    ax.set_xticklabels(worlds, fontsize=7.5)
    ax.set_ylim(0, 3.4)
    ax.set_title("自分で選ぶ: 戻した後の再実行", fontsize=10)
    ax.legend(fontsize=7.5, loc="upper right")
    for ax in axes:
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("反証が付いた初日の誤った訂正を、出典を選んで戻す（掲示板 #181 P0-A、固定点 #183。作り物、一度だけ数えた）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
