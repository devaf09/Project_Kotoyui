"""I49zzzzz P0-B の続きの図（掲示板 #210、固定点 #211）: 直前の発話を置いた時の 4 候補の点（S-鍵 と G）。

python tools/fig_i49zzzzz_p0b3.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b3.png]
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
KEY = "P0-B_直前の発話で記録が入れ替わるか（#210）"
MARK = {"単独正解": "正", "誤選択": "誤", "同点保留": "保留"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b3.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.4))
    for ax, m, unit in zip(axes, ("S-鍵", "G"), ("問い鍵の近さ", "共通の文字二つ組の数")):
        alone = res["問い単独"][m]
        rows = sorted(res["行"][m], key=lambda r: (r["条件"] != "直前の発話 + 問い", r["札"]))
        top = max([max(r["点"].values()) for r in rows] + [max(alone["点"].values())])
        for c, p in alone["点"].items():
            ax.plot(0, p, "s", ms=7, color="#9a9a9a", mew=1.4, label="問い単独（正誤なし）" if c == "組1_P" else None)
        ax.text(0, top * 1.1, "首位\n" + "・".join(alone["首位"]), ha="center", fontsize=7.5, color="#555555")
        labels = ["問い\n単独"]
        for x, r in enumerate(rows, start=1):
            for c, p in r["点"].items():
                hit = c == r["対象"]
                ax.plot(x, p, "o" if hit else "x", ms=9 if hit else 7, color="#5b4a8a" if hit else "#b5443a", mew=1.6, alpha=0.9,
                        label=("対象の記録" if hit else "別の記録") if x == 1 and c in (r["対象"], "組2_Q") else None)
            mk = MARK[r["区分"]]
            ax.text(x, top * 1.12, mk, ha="center", fontsize=9.5, color="#333333" if mk == "正" else "#b5443a")
            labels.append(r["札"])
        ax.axvline(0.5, color="#999999", lw=0.8, ls="--")
        ax.axvline(4.5, color="#999999", lw=0.8, ls="--")
        ax.text(2.5, -0.13 * top, "直前の発話 + 問い", ha="center", fontsize=8.5)
        ax.text(6.5, -0.13 * top, "直前の発話だけ", ha="center", fontsize=8.5)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_ylim(-0.2 * top, top * 1.25)
        ax.set_ylabel(unit, fontsize=8.5)
        g = res["対ごと"]
        ax.set_title(f"{m}: 4 候補の点（A = 作業名あり、B = 説明のみ）\n直前の発話 + 問いで両方向に切り替わった: A {'はい' if g[m + '・A 作業名あり・直前の発話 + 問い']['両方向で切り替わった'] else 'いいえ'}、"
                     f"B {'はい' if g[m + '・B 説明のみ・直前の発話 + 問い']['両方向で切り替わった'] else 'いいえ'}", fontsize=9.5)
        ax.legend(fontsize=8, loc="center left")
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("直前の発話で、引く記録が入れ替わるか（掲示板 #210、固定点 #211。作り物、4 記録・入力 9 つを一度だけ数えた。文は研究担当が書いた評価専用）", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
