"""I49zzzw の図: 人の話し合いで「先を予測する」を、片寄りの無い二択の対で数えた物（run139）。

左: 問いごとの当たり（半々 = .5）。条件（履歴の幅・候補の幅・先読みの距離）ごとに、時点の種類 3 つを並べる。ひげ = 揺れ（.5 ÷ √問いの数）。× = 確かめの世界。
右: 対の両方が当たった割合（当てずっぽう = .25）。

python tools/fig_i49zzzw_next.py [--numbers docs/numbers/i49zzzw_next.json] [--out docs/images/i49zzzw_next.png] [--read 文字の数え・珍しさ]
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
COLS = ("#5b4a8a", "#3f8f7a", "#e0a34a")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzw_next.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzw_next.png"))
    ap.add_argument("--read", default="文字の数え・珍しさ")
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run139_先を予測する二択の対"]
    conds = d["条件"]
    kinds = list(conds[0]["種類ごと"])
    labels = [f"履歴 {c['履歴の幅']}・候補 {c['候補の幅']}\n先読み {c['先読みの距離']}" for c in conds]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.6, 4.9))
    for z, key, nkey, chance, title in ((ax, "問いごとの当たり", "確かめの世界", 0.5, "問いごとの当たり（半々 = .5）"), (bx, "対の両方当たり", "確かめの世界の両方当たり", 0.25, "対の両方が当たった割合（当てずっぽう = .25）")):
        for j, k in enumerate(kinds):
            for i, c in enumerate(conds):
                m = c["種類ごと"][k]["読み方"][a.read]
                x = i + (j - 1) * 0.27
                z.bar(x, m[key], 0.25, color=COLS[j], label=k if i == 0 else None, yerr=m["揺れ"] if key == "問いごとの当たり" else None, ecolor="#444444", capsize=2)
                z.text(x, m[key] + (m["揺れ"] if key == "問いごとの当たり" else 0) + 0.012, f"{m[key]:.2f}"[1:], ha="center", fontsize=7.5)
                z.plot([x], [m[nkey]], marker="x", color="black", ms=5, ls="none", label="確かめの世界（履歴を別の対の物に替える）" if i == 0 and j == 0 else None)
        z.axhline(chance, color="black", lw=0.9, ls="--")
        z.set_xticks(range(len(conds)))
        z.set_xticklabels(labels, fontsize=8.5)
        z.set_ylim(0, 0.98)
        z.set_title(title, fontsize=10)
    ax.set_ylabel("割合")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left", ncol=2)
    n = conds[0]["種類ごと"]
    fig.suptitle(f"人の話し合いで「先を予測する」: 同じ候補 A・B を 2 つの時点に出して、正解を逆にする（{d['対話の数']} 対話、読み方 = {a.read}、run139）", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
