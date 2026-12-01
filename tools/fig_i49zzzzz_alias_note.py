"""I49zzzzz 段 6 の図: 本人が一度説明した呼び名を、後の返事の読みに使えるか（run156）。

呼び名を再使用する 6 会話の、当たり・誤った対象・保留。説明なし・正しい説明・対応先を替えた説明を、上限（記録の対応）と自動（説明の発言から）で並べる。

python tools/fig_i49zzzzz_alias_note.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_alias_note.png]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fig_i49zzzzz_paraphrase import stack  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KINDS = (("説明なし", "説明なし"), ("正しい説明", "正しい説明"), ("交換した説明", "対応先を替えた説明"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_alias_note.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    m = json.load(open(a.numbers, encoding="utf-8"))["run156"]["読み方ごと"]
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 3.6), sharey=True)
    for ax, col, title in ((axes[0], "上限（記録の対応）", "上限: 記録の対応をそのまま使う"), (axes[1], "自動（説明の発言から）", "自動: 説明の発言だけから置き換える")):
        stack(ax, [(lab, m[f"{col}・{k}"]["呼び名を再使用する版"]) for k, lab in KINDS])
        ax.set_xlim(0, 6)
        ax.set_xlabel("呼び名を再使用する 6 会話")
        ax.set_title(title, fontsize=10)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8, frameon=False, loc="lower center", ncol=3)
    fig.suptitle("run156: 本人が一度説明した呼び名を、後の返事の読みに使う（新しい 6 組、一度だけ）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.08, 1, 0.93))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
