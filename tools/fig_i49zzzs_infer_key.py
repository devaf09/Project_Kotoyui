"""I49zzzs 段 3 の図: 作業の鍵を本文から推定する（run129）。左 = 再言及の見分けと、初めてか再びかを分けられる割合。右 = 一番良い境での誤り（まとめた・分けた）。

python tools/fig_i49zzzs_infer_key.py [--numbers docs/numbers/i49zzzs_infer_key.json] [--out docs/images/i49zzzs_infer_key.png]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzs_infer_key.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzs_infer_key.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run129_作業の鍵を本文から推定"]
    ks = d["鍵ごと"]
    names = [k["鍵"].replace(" + ", " +\n") for k in ks]
    xs = range(len(ks))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.2, 4.6))
    ax.bar([x - 0.2 for x in xs], [k["再言及の見分け"] for k in ks], 0.4, color="#5b4a8a", label="再言及の見分け（一番近い前の行が同じ作業）")
    ax.bar([x + 0.2 for x in xs], [k["初めてか再びか"] for k in ks], 0.4, color="#9db7d5", label="初めてか再びかを分けられる割合")
    for x, k in zip(xs, ks):
        ax.text(x - 0.2, k["再言及の見分け"] + 0.01, f"{k['再言及の見分け']:.2f}", ha="center", fontsize=8)
        ax.text(x + 0.2, k["初めてか再びか"] + 0.01, f"{k['初めてか再びか']:.2f}", ha="center", fontsize=8)
    ax.axhline(ks[0]["当てずっぽう"], color="black", lw=1.0, ls="--", label=f"再言及の見分けの、当てずっぽう（{ks[0]['当てずっぽう']:.2f}）")
    ax.set_ylim(0, 1.35)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_ylabel("割合")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    ax.set_title(f"再言及の行 {ks[0]['再言及の行']}、初めての行 {ks[0]['初めての行']}", fontsize=10)
    m = [k["一番良い境での誤り"]["誤って 1 つにまとめた"] for k in ks]
    s = [k["一番良い境での誤り"]["誤って分けた"] for k in ks]
    bx.bar(list(xs), m, 0.55, color="#c0504d", label="誤って 1 つにまとめた（違う作業に入れた）")
    bx.bar(list(xs), s, 0.55, bottom=m, color="#e6b8b7", label="誤って分けた（再言及を新しいとした）")
    for x, a1, a2 in zip(xs, m, s):
        bx.text(x, a1 + a2 + 0.3, f"{a1} + {a2}", ha="center", fontsize=8.5)
    bx.set_ylim(0, 22)
    bx.set_yticks(range(0, 21, 5))
    bx.set_ylabel(f"行の数（{ks[0]['一番良い境での誤り']['行']} 行中）")
    bx.legend(fontsize=8.5, frameon=False, loc="upper left")
    bx.set_title("境を 1 つ置いて決めた時の誤り（一番良い境。上の限り）", fontsize=10)
    for z in (ax, bx):
        z.set_xticks(list(xs))
        z.set_xticklabels(names, fontsize=8.5)
    fig.suptitle(f"作業の鍵を本文から推定する（{d['話の数']} 話 {d['行の数']} 行、状態は渡す、run129）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
