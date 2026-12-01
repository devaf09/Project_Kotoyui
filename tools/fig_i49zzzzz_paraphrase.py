"""I49zzzzz 段 5 の図: 最後の一言を別の書き手が言い直すと、日誌で教えた関係はまだ使えるか（run154）。

左: 片側に決まる 16 会話の、当たり・誤った対象・保留（元の版と言い換えの版）。右: 言い換えの版を、正しい側の日誌と一致する物の語が残った例と消えた例に分けた内訳（主の読み方）。

python tools/fig_i49zzzzz_paraphrase.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_paraphrase.png]
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
COL = {"当たり": "#5b4a8a", "誤対象": "#c4605b", "保留": "#d9d9d9"}
LAB = {"当たり": "当たり", "誤対象": "誤った対象", "保留": "保留"}


def stack(ax, rows):
    """rows = [(名前, Counter)]。上から順に横の積み上げ棒。"""
    ys = list(range(len(rows)))[::-1]
    for y, (_, c) in zip(ys, rows):
        x0 = 0
        for k in ("当たり", "誤対象", "保留"):
            v = c.get(k, 0)
            ax.barh(y, v, left=x0, color=COL[k], label=LAB[k] if y == ys[0] else None)
            if v:
                ax.text(x0 + v / 2, y, str(v), ha="center", va="center", fontsize=9, color="#333" if k == "保留" else "white")
            x0 += v
    ax.set_yticks(ys)
    ax.set_yticklabels([n for n, _ in rows], fontsize=9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_paraphrase.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run154"]
    o = next(v for k, v in d.items() if k.startswith("元の版の行"))
    q = d["言い換えの版の行"]
    rd = d["独立の読み手（言い換え 16 例）"]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 4.6), gridspec_kw={"width_ratios": [1.25, 1]})
    stack(axes[0], [("人の読み手・言い換えの版", Counter({"当たり": rd["正しい側"], "誤対象": rd["もう一方"], "保留": rd["双方に合う"] + rd["判断材料不足"]})),
                    ("主（物＋動作＋組の和）・元の版", Counter(r["主"] for r in o)), ("主（物＋動作＋組の和）・言い換えの版", Counter(r["主"] for r in q)),
                    ("物だけ・元の版", Counter(r["物だけ"] for r in o)), ("物だけ・言い換えの版", Counter(r["物だけ"] for r in q))])
    axes[0].set_xlim(0, 16)
    axes[0].set_xlabel("片側に決まる 16 会話")
    axes[0].set_title("最後の一言を言い直す前と後", fontsize=10)
    axes[0].legend(fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.36), ncol=3)
    gone = [r for r in q if r["一致した鍵の数"]["正しい側"][0] == 0]
    kept = [r for r in q if r["一致した鍵の数"]["正しい側"][0] > 0]
    stack(axes[1], [(f"物の語が日誌に残った {len(kept)} 例", Counter(r["主"] for r in kept)), (f"物の語が日誌から消えた {len(gone)} 例", Counter(r["主"] for r in gone))])
    axes[1].set_xlim(0, max(len(gone), len(kept)))
    axes[1].set_xlabel("言い換えの版（主の読み方）")
    axes[1].set_title("正しい側の日誌と一致する物の語が、言い換えで残ったか", fontsize=10)
    fig.suptitle("run154: run153 の 16 会話の最後の一言だけを、別の書き手が自然に言い直す（日誌・履歴・数え方は固定、一度だけ）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
