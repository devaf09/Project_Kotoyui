"""I49zzzzz P0-B の続きの図（掲示板 #265、固定点 #266）: 操作と効果の間に一言を挟んだ対で、前後 1 行と平らな上位が何を読んだか。

python tools/fig_i49zzzzz_p0b17.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b17.png]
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
KEY = "P0-B_操作と効果の間に一言を挟む（#265）"
ROLE = {"05": "操作", "06": "効果", "07": "挟む一言"}
GOT, MAYBE, NONE, ROLEC = "#5b4a8a", "#c8c2d6", "#f2f2f2", "#c9a04a"


def lines_of(x):
    out = []
    for col, r in x["結果"].items():
        name = col.split(" ")[1]
        out.append((f"{name}・起点 {'・'.join(r['起点'])} の前後 1 行", set(r["和集合"]["取得集合"]), set()))
        c = r["対照"]
        full = c["境目の同点の件数"] == c["境目から入る数"]
        out.append((f"{name}・平らな上位 {r['和集合']['返却数']} 行（対照）", set(c["確実に入る行"]) | (set(c["境目の同点の行"]) if full else set()),
                    set() if full else set(c["境目の同点の行"])))
    up = x["上限診断"]
    out.append((f"診断・{up['起点']} を指定した前後 1 行（別欄）", set(up["取得集合"]), set()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b17.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]["版"]
    fig, axes = plt.subplots(2, 1, figsize=(12, 7.4))
    for ax, (v, x) in zip(axes, res.items()):
        order = x["順"]
        ls = lines_of(x)
        n = len(ls)
        for y, (label, got, maybe) in enumerate(ls):
            yy = n - y - 1
            for k, i in enumerate(order):
                c = GOT if i in got else (MAYBE if i in maybe else NONE)
                ax.add_patch(plt.Rectangle((k, yy), 0.92, 0.85, color=c))
                if i in got or i in maybe:
                    ax.text(k + 0.46, yy + 0.42, i, ha="center", va="center", fontsize=8, color="white" if i in got else "black")
            ok = [ROLE[r] for r in ("05", "06") if r in got]
            ax.text(-0.3, yy + 0.42, label, ha="right", va="center", fontsize=8.5)
            ax.text(10.3, yy + 0.42, "根拠: " + ("・".join(ok) if ok else "無し") + ("（同点の行は入るか未定）" if maybe else ""), va="center", fontsize=8.5)
        for k, i in enumerate(order):
            ax.text(k + 0.46, n + 0.1, i + ("\n" + ROLE[i] if i in ROLE else ""), ha="center", va="bottom", fontsize=7.5, color=ROLEC if i in ROLE else "black")
        ax.set_xlim(-7.5, 15.5)
        ax.set_ylim(-0.2, n + 1.0)
        ax.axis("off")
        ax.set_title(f"版 {v}（並びは左から本文の順）", fontsize=10, loc="left")
    fig.suptitle("操作と効果の間に一言を挟むと、前後 1 行は効果に届くか（紫 = 読んだ行、薄紫 = 境目の同点で入るか未定）", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
