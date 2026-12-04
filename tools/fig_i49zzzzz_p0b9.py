"""I49zzzzz P0-B の続きの図（掲示板 #229、固定点 #230）: 既存の木で親を選んでから子を読み直した時、最後に選んだ行の表。

python tools/fig_i49zzzzz_p0b9.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b9.png]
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
KEY = "P0-B_既存の木で親から子を読み直す（#229）"
COLOR = {"正": "#5b4a8a", "誤・束は残った": "#b5443a", "誤・束が落ちた": "#7a2d27", "保留": "#c9a04a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b9.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    heads = ["平らな検索\n（302 行）", "束 1 つ", "束 2 つ", "束 4 つ", "束 8 つ", "診断: 正解の\n束を手で渡す"]
    lines = [(c, k) for c in res["条件"] for k in ("数え", "行の鍵の和")]
    fig, ax = plt.subplots(figsize=(15, 6.6))
    n = len(lines)
    for y, (cond, kind) in enumerate(lines):
        v = res["条件"][cond][kind]
        right = res["条件"][cond]["正解の行"]
        cells = [(v["平らな検索"]["選んだ行"], True, 302)]
        cells += [(v["残す束ごと"][k]["選んだ行"], v["残す束ごと"][k]["正解の束が残った"], v["残す束ごと"][k]["比べた葉の数"]) for k in "1248"]
        cells += [(v["診断_正解の束を手で渡す"]["選んだ行"], True, v["診断_正解の束を手で渡す"]["比べた葉の数"])]
        for x, (pick, kept, leaves) in enumerate(cells):
            kind_c = "保留" if pick is None else ("正" if pick == right else ("誤・束は残った" if kept else "誤・束が落ちた"))
            ax.add_patch(plt.Rectangle((x, n - 1 - y), 0.96, 0.9, color=COLOR[kind_c]))
            ax.text(x + 0.48, n - 1 - y + 0.45, f"{pick or '同点保留'}\n葉 {leaves}", ha="center", va="center", fontsize=9, color="white")
        tie = f"、親の首位同点 {v['親の首位同点の数']}" if v["親の首位同点の数"] > 1 else ""
        ax.text(-0.06, n - 1 - y + 0.45, f"{cond}（正解 {right}）\n親 = {kind}: 正解の束は {v['親での正解の束の順位']} 位{tie}", ha="right", va="center", fontsize=8.5)
    for x, h in enumerate(heads):
        ax.text(x + 0.48, n + 0.08, h, ha="center", va="bottom", fontsize=9.5)
    for i, (name, color) in enumerate(COLOR.items()):
        ax.add_patch(plt.Rectangle((6.15, n - 1 - i * 0.6), 0.2, 0.4, color=color))
        ax.text(6.4, n - 0.8 - i * 0.6, name, va="center", fontsize=8.5)
    ax.set_xlim(-2.6, 7.6)
    ax.set_ylim(0, n + 0.9)
    ax.axis("off")
    fig.suptitle("既存の木（1 冊・8 行ごとの 38 束）で、親を選んでから子を読み直す（掲示板 #229、固定点 #230。302 行、一度だけ数えた。最後の束だけ 6 行）", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
