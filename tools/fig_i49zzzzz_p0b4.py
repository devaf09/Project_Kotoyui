"""I49zzzzz P0-B の続きの図（掲示板 #214、固定点 #215）: 302 行の合成資料で、正解行 T の点と順位。

python tools/fig_i49zzzzz_p0b4.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b4.png]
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
KEY = "P0-B_302 行で根拠の行を探す（#214）"
A, U, I = "ア S 行ごとの鍵", "ウ G 文字二つ組", "イ 1 本に重ねる（別欄）"
NEAR, FAR = "近 F→T→N", "遠 T→F→N"
CASES = [(r, q) for r in ("競合無", "競合有") for q in ("問い1", "問い2")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b4.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    c = res["条件"]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.2))
    for ax, col, unit in zip(axes[:2], (A, U), ("問いの鍵との近さ", "共通の文字二つ組の数")):
        for x, (r, q) in enumerate(CASES):
            v = c[f"{col}・{NEAR}・{r}・{q}"]
            best_f = max(p for i, p in v["上位五つ"] if i.startswith("F")) if any(i.startswith("F") for i, _ in v["上位五つ"]) else 0
            ax.bar(x - 0.27, v["T_の点"], 0.25, color="#5b4a8a", label="正解行 T" if x == 0 else None)
            other = list(v["通常行か競合行の点"].items())[0]
            ax.bar(x, other[1], 0.25, color="#b5443a" if other[0] == "C" else "#9a9a9a", label={0: "通常行 N", 2: "競合行 C"}.get(x))
            ax.bar(x + 0.27, best_f, 0.25, color="#c9a04a", label="無関係な 300 行の最大" if x == 0 else None)
            ax.text(x, v["T_の点"] * 1.03, f"T − 次点\n{v['T_引く最強の別の行']:.3g}", ha="center", fontsize=8)
        ax.axhline(0, color="#333333", lw=0.8)
        ax.set_xticks(range(4))
        ax.set_xticklabels([f"{r}\n{q}" for r, q in CASES], fontsize=9)
        ax.set_ylim(top=max(c[f"{col}・{NEAR}・{r}・{q}"]["T_の点"] for r, q in CASES) * 1.3)
        ax.set_ylabel(unit, fontsize=8.5)
        ax.set_title(f"{col}: 単独正解 {res['まとめ'][col]['単独正解']} / 8\n（近と遠で行ごとの点は同じ = 動作確認。距離の効果は測れていない）", fontsize=9.5)
        ax.legend(fontsize=8, loc="upper right")
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    ax = axes[2]
    for x, (r, q) in enumerate(CASES):
        for k, (d, color) in enumerate(((NEAR, "#5b4a8a"), (FAR, "#c9a04a"))):
            rank = c[f"{I}・{d}・{r}・{q}"]["T_の順位"]
            ax.bar(x + (k - 0.5) * 0.36, rank, 0.32, color=color, label=d if x == 0 else None)
            ax.text(x + (k - 0.5) * 0.36, rank * 1.08, str(rank), ha="center", fontsize=8.5)
    ax.axhline(151.5, color="#999999", lw=0.8, ls="--")
    ax.text(3.45, 160, "真ん中", fontsize=7.5, color="#777777", ha="right")
    ax.set_yscale("log")
    ax.set_ylim(1, 600)
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"{r}\n{q}" for r, q in CASES], fontsize=9)
    ax.set_ylabel("正解行 T の順位（302 行中、1 が首位）", fontsize=8.5)
    ub = res["上限確認"]
    ax.set_title(f"{I}: 単独正解 0 / 8\n（上限確認 = T の文そのものを問いにすると 近 {ub[I + '・' + NEAR + '・競合有']['T_の順位']} 位、遠 {ub[I + '・' + FAR + '・競合有']['T_の順位']} 位）", fontsize=9.5)
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("302 行の合成資料で根拠の行を探す（掲示板 #214、固定点 #215。作り物、一度だけ数えた。答えの人名は未評価。自然な一冊を読めたという意味ではない）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
