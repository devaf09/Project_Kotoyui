"""I49zzzzz P0-B の続きの図（掲示板 #351、固定点 #352）: 主の板と日誌の答えの分け（一致・対立・片方保留・両方保留）を、原文と言い換え、差の有る版と両方に通る版で並べる。

python tools/fig_i49zzzzz_p0b33.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b33.png]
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
KEY = "P0-B_板と日誌の答えを並べる（#351）"
KINDS = ("一致", "対立", "片方保留・板だけ答えた", "片方保留・日誌だけ答えた", "両方保留")
COLORS = ("#5b8a5b", "#b04a4a", "#c9a04a", "#5b4a8a", "#cccccc")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b33.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    R = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    bars = []
    for src, lab in (("原文_run153", "原文"), ("言い換え_run154", "言い換え")):
        for side, sl in (("意味に差の有る版", "差の有る版（16）"), ("両方に通る版", "両方に通る版（8）")):
            bars.append((f"{lab}・{sl}", R[src]["読み方"]["主の板"][side]["分け"]))
    fig, ax = plt.subplots(figsize=(10, 4))
    y = list(range(len(bars)))[::-1]
    for (lab, k), yy in zip(bars, y):
        left = 0
        for kind, c in zip(KINDS, COLORS):
            v = k[kind]
            if v:
                ax.barh(yy, v, left=left, color=c)
                ax.text(left + v / 2, yy, str(v), ha="center", va="center", fontsize=9, color="white" if c != "#cccccc" else "black")
            left += v
    ax.set_yticks(y)
    ax.set_yticklabels([b[0] for b in bars])
    ax.set_xlabel("会話の数")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=k) for k, c in zip(KINDS, COLORS)], fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    ax.set_title("主の板は呼び掛けで決まった 6 / 16 だけ答え、対の a・b で同じ名前。対立では原文で日誌 2 / 2、言い換えで日誌 1・板 1 が正しい", fontsize=9)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
