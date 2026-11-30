"""I49zzzs（run116）の図: 左は件数と次元ごとの「作業 → 状態」の当たり（鍵が別々・似せる）。右は保持と更新（1024 次元・8 件）で、
上が「替えた作業が新しい状態を返す割合」、下が「替えていない作業の当たり」。

python tools/fig_i49zzzs.py [--numbers docs/numbers/i49zzzs.json] [--out docs/images/i49zzzs.png]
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
COL = {16: "#c0504d", 64: "#e39b3b", 256: "#7a9a3c", 1024: "#4878a8", 4096: "#5b4a8a"}
HOW = (("足すだけ", None, "#888888", "o", "足すだけ"), ("古い状態を渡して引く", None, "#4878a8", "s", "古い状態を渡して引く"), ("自分で読んで引く", None, "#7a9a3c", "x", "自分で読んで引く"),
       ("薄める", 2, "#c0504d", "^", "薄める（半減期 2）"), ("薄める", 8, "#e39b3b", "v", "薄める（半減期 8）"), ("薄める", 32, "#5b4a8a", "D", "薄める（半減期 32）"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzs.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzs.png"))
    ap.add_argument("--dims", type=int, default=1024)
    ap.add_argument("--k", type=int, default=8)
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    fig = plt.figure(figsize=(15.5, 6.6))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.25, 1, 1])
    ax = fig.add_subplot(gs[:, 0])
    for kind, ls in (("別々", "-"), ("似せる", "--")):
        for dim, c in COL.items():
            rows = [x for x in d["件数と次元"] if x["鍵"] == kind and x["次元"] == dim]
            ax.plot(range(len(rows)), [x["作業から状態"] for x in rows], ls, color=c, marker="o", ms=4, label=f"{dim} 次元・鍵 {kind}")
    ks = [x["件数"] for x in d["件数と次元"] if x["鍵"] == "別々" and x["次元"] == 16]
    ax.axhline(d["件数と次元"][0]["偶然"], color="gray", lw=0.8, ls=":")
    ax.text(0.02, d["件数と次元"][0]["偶然"] - 0.045, "当てずっぽう。足すだけの持ち方はここ", fontsize=8, color="gray")
    ax.set_xticks(range(len(ks)))
    ax.set_xticklabels(ks)
    ax.set_xlabel("一緒に持つ作業の数")
    ax.set_ylabel("作業 → 状態 の当たり")
    ax.set_ylim(0.15, 1.03)
    ax.set_title("結んで足す形: 件数と次元（表は全部 1.0）", fontsize=10.5)
    ax.legend(fontsize=7.5, ncol=2, loc="lower left", frameon=False, bbox_to_anchor=(0.0, 0.13))
    for col, kind in enumerate(("別々", "似せる"), 1):
        for row, (key, title) in enumerate((("新しい状態を返す", "替えた作業が新しい状態を返す"), ("替えていない作業の当たり", "替えていない作業の当たり"))):
            bx = fig.add_subplot(gs[row, col])
            for how, half, c, m, lab in HOW:
                rows = [x for x in d["保持と更新"] if x["鍵"] == kind and x["次元"] == a.dims and x["件数"] == a.k and x["更新"] == how and x["半減期"] == half]
                bx.plot(range(len(rows)), [x[key] for x in rows], color=c, marker=m, ms=5, lw=1.3, label=lab)
            fs = [x["間の組"] for x in d["保持と更新"] if x["鍵"] == kind and x["次元"] == a.dims and x["件数"] == a.k and x["更新"] == "足すだけ"]
            bx.set_xticks(range(len(fs)))
            bx.set_xticklabels(fs)
            bx.set_ylim(-0.04, 1.06)
            bx.set_title(f"{title}（鍵 {kind}）", fontsize=9.5)
            if row == 1:
                bx.set_xlabel("間に足した、聞かない組の数")
            if col == 2 and row == 0:
                bx.legend(fontsize=7.5, loc="center left", bbox_to_anchor=(1.01, -0.1), frameon=False)
    fig.suptitle(f"作業と状態の組を波で持つ（run116。右は {a.dims} 次元・{a.k} 件。繰り返し {d['繰り返し']}）", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 0.99, 0.96))
    fig.savefig(a.out, dpi=170, bbox_inches="tight")
    print(a.out)


if __name__ == "__main__":
    main()
