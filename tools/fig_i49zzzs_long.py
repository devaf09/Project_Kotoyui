"""I49zzzs 段 3 の図: 作業の鍵を本文から推定する形を、長い履歴（2 話 × 13 行、作業 4 つ。run138）で数え直す。

左: 再言及の見分け（一番近い前の行が同じ作業か）を、短い話（run129）と長い履歴（run138）で並べる。
中: 長い履歴で、戻りの距離（同じ作業の一番新しい前の行までの行の数）ごとの当たり。
右: 長い履歴で、境を 1 つ置いた時の誤り（一番良い境。上の限り）。

python tools/fig_i49zzzs_long.py [--numbers docs/numbers/i49zzzs_infer_key.json] [--out docs/images/i49zzzs_long.png]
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
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzs_long.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    allnum = json.load(open(a.numbers, encoding="utf-8"))
    short, long_ = allnum["run129_作業の鍵を本文から推定"]["鍵ごと"], allnum["run138_長い履歴"]["鍵ごと"]
    names = [k["鍵"].replace(" + ", " +\n") for k in long_]
    xs = range(len(long_))
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(15.0, 4.8), gridspec_kw=dict(width_ratios=[1.25, 1.25, 1]))
    for j, (ks, col, lab) in enumerate(((short, "#b9aed6", f"短い話（1 話 4 行ほど、再言及 {short[0]['再言及の行']} 行。run129）"), (long_, "#5b4a8a", f"長い履歴（1 話 13 行、再言及 {long_[0]['再言及の行']} 行。run138）"))):
        for i, k in enumerate(ks):
            x = i + (j - 0.5) * 0.38
            ax.bar(x, k["再言及の見分け"], 0.36, color=col, label=lab if i == 0 else None)
            ax.text(x, k["再言及の見分け"] + 0.012, f"{k['再言及の見分け']:.2f}", ha="center", fontsize=8)
    ax.axhline(short[0]["当てずっぽう"], color="#8f84b3", lw=1.0, ls="--", label=f"当てずっぽう・短い話（{short[0]['当てずっぽう']:.2f}）")
    ax.axhline(long_[0]["当てずっぽう"], color="black", lw=1.0, ls="--", label=f"当てずっぽう・長い履歴（{long_[0]['当てずっぽう']:.2f}）")
    ax.set_xticks(list(xs))
    ax.set_xticklabels(names, fontsize=8.5)
    ax.set_ylim(0, 1.42)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylabel("割合")
    ax.set_title("再言及の見分け（一番近い前の行が同じ作業）", fontsize=10)
    ax.legend(fontsize=7.8, frameon=False, loc="upper left")
    gaps = [g for g in long_[0]["戻りの距離ごと"] if long_[0]["戻りの距離ごと"][g]["行"] > 1]
    cols = ("#4878a8", "#e0a34a", "#7fa37f")
    for j, g in enumerate(gaps):
        n = long_[0]["戻りの距離ごと"][g]["行"]
        for i, k in enumerate(long_):
            v = k["戻りの距離ごと"][g]["当たり"]
            x = i + (j - (len(gaps) - 1) / 2) * 0.38
            bx.bar(x, v, 0.36, color=cols[j], label=f"{g}（{n} 行）" if i == 0 else None)
            bx.text(x, v + 0.15, str(v), ha="center", fontsize=9)
        bx.plot([-0.5, len(long_) - 0.5], [n, n], color=cols[j], lw=0.8, ls=":")
    bx.set_xticks(list(xs))
    bx.set_xticklabels(names, fontsize=8.5)
    bx.set_ylim(0, 15.5)
    bx.set_ylabel("当たった行の数（点線 = その距離の行の数）")
    bx.set_title("長い履歴: 戻りの距離ごとの当たり", fontsize=10)
    bx.legend(fontsize=8.5, frameon=False, loc="upper left")
    for i, k in enumerate(long_):
        e = k["一番良い境での誤り"]
        m, s = e["誤って 1 つにまとめた"], e["誤って分けた"]
        cx.bar(i, m, 0.6, color="#c0504d", label="誤って 1 つにまとめた" if i == 0 else None)
        cx.bar(i, s, 0.6, bottom=m, color="#e6b8b7", label="誤って分けた" if i == 0 else None)
        cx.text(i, m + s + 0.2, f"{m} + {s}", ha="center", fontsize=9)
    cx.set_xticks(list(xs))
    cx.set_xticklabels(names, fontsize=8.5)
    cx.set_ylim(0, 16)
    cx.set_ylabel(f"誤った行（{long_[0]['一番良い境での誤り']['行']} 行中）")
    cx.set_title("長い履歴: 一番良い境での誤り（上の限り）", fontsize=10)
    cx.legend(fontsize=8.5, frameon=False, loc="upper right")
    fig.suptitle("作業の鍵を本文から推定する: 長い履歴（2 話 × 13 行、作業 4 つ、行き来と言い換えが有る）で数え直す（run138）", fontsize=11)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
