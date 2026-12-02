"""I49zzzzz 段 8 の下調べの図: 初回に読み落とした一言を一度読み直す（小さい作り物 15 行）。

左: 方式ごとに、種類（反転 6・十分 6・無い 3）ごとの当たり と 保留。右: 反転の行で、手掛かりの位置（最後の一言の何個前か）ごとの当たり。

python tools/fig_i49zzzzz_reread.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_reread.png]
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
KEY = "段8_読み直し_小さい作り物"
SHORT = ("① 直ちに答える", "② 同じ一言を再読", "③ 一番近い未読を足す", "③' 参照: 指定の発話")
KINDS = (("反転", 6, "#5b4a8a"), ("十分", 6, "#8e86b5"), ("無い", 3, "#c9c4de"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_reread.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    methods = list(run["数"])
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=(1.6, 1)))
    w = 0.26
    for i, m in enumerate(methods):
        c = run["数"][m]
        for j, (k, n, col) in enumerate(KINDS):
            v = int(c["種類ごとの当たり"][k].split(" / ")[0])
            x = i + (j - 1) * w
            ax.bar(x, v, w * 0.9, color=col, label=f"{k}（{n}）の当たり" if i == 0 else None)
            ax.bar(x, n - v, w * 0.9, bottom=v, color="none", edgecolor=col, hatch="//", linewidth=0.8, label="保留（斜線）" if i == 0 and j == 2 else None)
            ax.text(x, n + 0.15, f"{v}/{n}", ha="center", fontsize=8)
        ax.text(i, 7.2, f"救った {c['救った']}・壊した {c['壊した']}\n点差だけ膨らんだ {c['同じ情報で点差だけ膨らんだ']}", ha="center", fontsize=8)
    ax.set_xticks(range(len(methods)))
    ax.set_xticklabels(SHORT, fontsize=9)
    ax.set_ylim(0, 8.3)
    ax.set_ylabel("行の数")
    ax.set_title("方式ごとの当たり（種類別）", fontsize=11)
    ax.legend(fontsize=8, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.1))
    for i, m in enumerate(methods):
        rows = run["行ごと"][m]
        hit = [sum(rows[f"反転_{p}_{s}"]["後"] == "当たり" for s in "甲乙") for p in (1, 2, 3)]
        bx.plot((1, 2, 3), [h + (i - 1.5) * 0.06 for h in hit], marker="o", label=SHORT[i])
    bx.set_xticks((1, 2, 3))
    bx.set_xticklabels(("1 つ前", "2 つ前", "3 つ前"))
    bx.set_xlabel("反転の手掛かりの位置（最後の一言から）")
    bx.set_ylabel("当たり（各位置 2 行）")
    bx.set_ylim(-0.3, 2.5)
    bx.set_title("反転: 手掛かりの位置ごと", fontsize=11)
    bx.legend(fontsize=8, loc="upper right")
    fig.suptitle("初回に読み落とした一言を一度読み直す（作り物 15 行、掲示板 #152）", fontsize=12)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
