"""I49zzzzz P0-B の続きの図（掲示板 #217、固定点 #218）: 文字が残らない問い 3 と、読む順だけで正解が変わる対。

python tools/fig_i49zzzzz_p0b5.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b5.png]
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
KEY = "P0-B_行の検索が効く範囲の追試（#217）"
A, U = "ア S 行ごとの鍵", "ウ G 文字二つ組"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b5.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    ax = axes[0]
    for x, rival in enumerate(("競合無", "競合有")):
        v = res["問い3"][rival][A]
        other = list(v["通常行か競合行の点"].items())[0]
        ax.bar(x - 0.27, v["T_の点"], 0.25, color="#5b4a8a", label="正解行 T" if x == 0 else None)
        ax.bar(x, other[1], 0.25, color="#b5443a" if other[0] == "C" else "#9a9a9a", label={0: "通常行 N", 1: "競合行 C"}[x])
        ax.bar(x + 0.27, v["上位五つ"][0][1], 0.25, color="#c9a04a", label="首位（無関係な行）" if x == 0 else None)
        ax.text(x, 0.046, f"T は {v['T_の順位']} 位 / 302\n文字二つ組は 302 行とも 0 = 保留", ha="center", fontsize=8.5)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["競合無", "競合有"], fontsize=9)
    ax.set_ylim(-0.03, 0.062)
    ax.set_ylabel("問いの鍵との近さ", fontsize=8.5)
    ax.set_title("① 文字が残らない問い 3（遠 T→F→N）: 行ごとの鍵", fontsize=9.5)
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    for ax, col, unit in zip(axes[1:], (A, U), ("問いの鍵との近さ", "共通の文字二つ組の数")):
        for x, order in enumerate(("U→F→V", "V→F→U")):
            v = res["順の対"][order][col]
            for k, name in enumerate(("U", "V")):
                right = v["正解の行"] == name
                ax.bar(x + (k - 0.5) * 0.36, v[f"{name}_の点"], 0.32, color="#5b4a8a" if right else "#b5443a", label={(0, True): "正解の行（先に出た方）", (0, False): "もう片方"}.get((x, right)))
                ax.text(x + (k - 0.5) * 0.36, v[f"{name}_の点"] * 1.01, f"{name}\n{v[f'{name}_の点']:.4g}", ha="center", fontsize=8.5)
            ax.text(x, v["U_の点"] * 1.16, v["区分"], ha="center", fontsize=9.5, color="#333333" if v["区分"] == "単独正解" else "#b5443a")
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["U→F→V（正解 U）", "V→F→U（正解 V）"], fontsize=9)
        ax.set_ylim(0, res["順の対"]["U→F→V"][col]["U_の点"] * 1.3)
        ax.set_ylabel(unit, fontsize=8.5)
        ax.set_title(f"② 読む順だけで正解が変わる対: {col}\n（2 つの版で行ごとの点は同じ。両方向の単独正解は無し）", fontsize=9.5)
        ax.legend(fontsize=8, loc="lower center")
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("行の検索が効く範囲の追試（掲示板 #217、固定点 #218。作り物、302 行、一度だけ数えた。二方向の比べは 1 対）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
