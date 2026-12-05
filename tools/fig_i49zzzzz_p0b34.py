"""I49zzzzz P0-B の続きの図（掲示板 #358、固定点 #359）: 従来方式と文の波の 2 つの読み方の 当たり・誤対象・保留（原文・言い換えの差の有る版、両方に通る版）。

python tools/fig_i49zzzzz_p0b34.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b34.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KEY = "P0-B_文の波で日誌と返事を比べる（#358）"
METHODS = ("従来", "波・日誌ごと", "波・重ねた記憶")


def counts(x, m):
    return x[m] if m == "従来" else x[m]["採点"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b34.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    R = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    panels = [("原文・差の有る版（16）", R["原文_run153"]["意味に差の有る版"], ("当たり", "誤対象", "保留")),
              ("言い換え・差の有る版（16）", R["言い換え_run154_差の有る版"], ("当たり", "誤対象", "保留")),
              ("両方に通る版（8）", R["原文_run153"]["両方に通る版"], ("保留できた", "断定"))]
    colors = {"当たり": "#5b8a5b", "誤対象": "#b04a4a", "保留": "#cccccc", "保留できた": "#5b4a8a", "断定": "#c9a04a"}
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    for ax, (title, x, kinds) in zip(axes, panels):
        for i, m in enumerate(METHODS):
            c, left = counts(x, m), 0
            for k in kinds:
                v = c.get(k, 0)
                if v:
                    ax.barh(i, v, left=left, color=colors[k])
                    ax.text(left + v / 2, i, str(v), ha="center", va="center", fontsize=9, color="white" if k != "保留" else "black")
                left += v
        ax.set_yticks(range(len(METHODS)))
        ax.set_yticklabels(METHODS)
        ax.invert_yaxis()
        ax.set_title(title, fontsize=10)
    fig.legend(handles=[Patch(color=v, label=k) for k, v in colors.items()], loc="lower center", ncol=5, fontsize=8)
    fig.suptitle("文の波は言い換えで当たりを 7 から 9〜10 へ戻したが、保留が 0 に成り、両方に通る版は 8 全部で断定した", fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.92))
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
