"""I49zzzzz P0-B の続きの図（掲示板 #204、固定点 #205）: 言い換え 8 問の検索の点（S-鍵 と G）と、側の読みの区分。

python tools/fig_i49zzzzz_p0b2.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b2.png]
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
KEY = "P0-B_言い換えから記録を引く（#204）"
KINDS = (("正しい記録を選んだ", "#5b4a8a"), ("別記録を選んだが側だけ一致", "#c9a04a"), ("別記録を選び側も違う", "#b5443a"), ("検索同点で保留", "#9a9a9a"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b2.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.4), gridspec_kw=dict(width_ratios=[1.3, 1.3, 0.8]))
    for ax, m, unit in zip(axes[:2], ("S-鍵", "G"), ("問い鍵の近さ", "共通の文字二つ組の数")):
        rows = res["検索"][m]
        for x, r in enumerate(rows):
            for c, p in r["点"].items():
                hit = c == r["対象"]
                ax.plot(x, p, "o" if hit else "x", ms=9 if hit else 7, color="#5b4a8a" if hit else "#b5443a", mew=1.6, alpha=0.9,
                        label=("対象の記録" if hit else "別の記録") if x == 0 and c in (r["対象"], "組2_Q") else None)
            mark = {"1 位単独正解": "正", "首位同点": "同点", "別記録が単独 1 位": "別"}[r["区分"]]
            ax.text(x, ax.get_ylim()[1], "", fontsize=1)
            r["_mark"] = mark
        top = max(max(r["点"].values()) for r in rows)
        for x, r in enumerate(rows):
            ax.text(x, top * 1.08, r["_mark"], ha="center", fontsize=9, color="#333333" if r["_mark"] == "正" else "#b5443a")
        ax.axvline(7.5, color="#999999", lw=0.8, ls="--")
        ax.set_xticks(range(len(rows)))
        ax.set_xticklabels([r["番号"].replace("原文・", "原文\n") for r in rows], fontsize=8)
        ax.set_ylim(min(-0.05 * top, -0.06), top * 1.16)
        ax.set_ylabel(unit, fontsize=8.5)
        s = res["まとめ"]
        ax.set_title(f"{m}: 4 候補の点（ア = 語を残す、イ = 大きく替える。右 4 つは動作確認）\n1 位単独正解 ア {s[m + '・ア']['1 位単独正解']} / 4、イ {s[m + '・イ']['1 位単独正解']} / 4（均等に選ぶ目安 1 / 4）", fontsize=9.5)
        ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(0.0, 0.9))
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    ax = axes[2]
    for x, m in enumerate(("S-鍵", "G")):
        b = 0
        for k, color in KINDS:
            v = res["側の読み"][m]["区分ごとの数"].get(k, 0)
            ax.bar(x, v, 0.6, bottom=b, color=color, label=k if x == 0 else None)
            if v:
                ax.text(x, b + v / 2, str(v), ha="center", va="center", fontsize=9, color="white")
            b += v
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["S-鍵", "G"], fontsize=9)
    ax.set_ylim(0, 74)
    ax.set_title("側の読み 56（8 問 × 7 場面）\n位置を外から与えると 56 / 56 が正しい側", fontsize=9.5)
    ax.legend(fontsize=7.5, loc="upper center", ncol=1)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("言い換えた問いから目的の記録を引けるか（掲示板 #204、固定点 #205。作り物、4 記録・独立な検索問題は 8 問、一度だけ数えた）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
