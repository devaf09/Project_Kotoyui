"""I49zzzzz P0-B の続きの図（掲示板 #258〜#260）: 未知の道具の盲検で、札ごとに返った行と、根拠の行が入ったか。

python tools/fig_i49zzzzz_p0b15.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b15.png]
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
KEY = "P0-B_未知の道具の盲検（#258）"
PROOF, ALT, OTHER, NONE = "#5b4a8a", "#9d8fc2", "#c9a04a", "#f2f2f2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b15.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    ids = [f"{i:02d}" for i in range(1, 17)]
    fig, axes = plt.subplots(2, 1, figsize=(13, 6.4))
    for ax, q in zip(axes, ("用途", "素材")):
        least = set(res["根拠"][q]["最小"])
        alt = set(x for g in res["根拠"][q]["別の組"] for x in g) - least
        tags = list(res["問い"][q]["札ごと"])
        for y, t in enumerate(tags):
            got = set(res["問い"][q]["札ごと"][t])
            for x, i in enumerate(ids):
                c = (PROOF if i in least else ALT if i in alt else OTHER) if i in got else NONE
                ax.add_patch(plt.Rectangle((x, len(tags) - y - 1), 0.92, 0.85, color=c))
                if i in got:
                    ax.text(x + 0.46, len(tags) - y - 0.57, i, ha="center", va="center", fontsize=8, color="white" if i in least | alt else "black")
            ok = "最小の根拠がそろう" if least <= got else "最小の根拠が欠ける（" + "・".join(sorted(least - got)) + "）"
            ax.text(16.3, len(tags) - y - 0.57, f"札 {t}（{res['札の対応'][t]}）: {ok}", va="center", fontsize=8.5)
        for x, i in enumerate(ids):
            mark = "最小" if i in least else ("別の組" if i in alt else "")
            ax.text(x + 0.46, len(tags) + 0.15, f"{i}\n{mark}", ha="center", va="bottom", fontsize=7.5)
        ax.set_xlim(-0.2, 27)
        ax.set_ylim(-0.2, len(tags) + 1.1)
        ax.axis("off")
        ax.set_title(f"問い: {q}（濃い紫 = 最小の根拠の行、薄い紫 = 別の組の行、黄 = それ以外、灰 = 返らなかった）", fontsize=10, loc="left")
    fig.suptitle("未知の道具の盲検: 札ごとに返った行（16 行の場面 1 つ。札の対応は開封後に記入）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
