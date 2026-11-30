"""I49zzzp（run102・103）の図: 左は合図を替えた対での読み方ごとの対の数、右は別の題材の 24 文で学んだ状態の当たり。

python tools/fig_i49zzzp_q12.py [--numbers docs/numbers/i49zzzp_q12.json] [--out docs/images/i49zzzp_q12.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SHORT = ("前の行だけ、束を引く（ラベル）、前の行だけ（文）", "最新の値、目標の下に物", "ラベルの数え（6 つ）", "履歴の全部（文）", "束を引く（文）の 3 つ", "状態の表（人の印）")


def frac(t):
    a, b = t.split("/")
    return int(a) / int(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzp_q12.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzp_q12.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw=dict(width_ratios=[1.25, 1]))
    R = list(d["run102"]["読み方"].values())
    y = np.arange(len(R))
    both = np.array([r["両方当たり"] for r in R])
    one = np.array([r["片方だけ"] for r in R])
    none = np.array([r["両方外れ"] for r in R])
    ax.barh(y, both, color="#2ca02c", label="対の両方に当たり")
    ax.barh(y, one, left=both, color="#c9c9c9", label="片方だけ（いつも同じ候補を選ぶ形）")
    ax.barh(y, none, left=both + one, color="#f4a3a3", label="両方外れ、または同点")
    ax.set_yticks(y)
    ax.set_yticklabels(SHORT, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 12)
    ax.set_xlabel("対の数（12 対。違うのは最後の問い掛けの 1 行だけ）")
    ax.set_title("合図を替えた対: 状態の表も含めて、ほぼ 0 対", fontsize=10)
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.4, -0.16), ncol=3)
    T = d["run103"]
    labs, real, null = [], [], []
    for m in ("一番近い行", "群の真ん中"):
        x = T["学びの中_題材を抜く"][m]
        labs.append(f"学びの中\n（題材を抜く）\n{m}")
        real.append(frac(x["本番"]))
        null.append(frac(x["確かめの世界"]))
    for tb, nm in (("scene_items_v3.tsv", "v3 の表へ"), ("q12_cues.tsv", "合図の表へ")):
        for m in ("一番近い行", "群の真ん中"):
            x = T["表へ"][tb]["当て方"][m]
            labs.append(f"{nm}\n（{T['表へ'][tb]['行']} 行）\n{m}")
            real.append(x["本番"])
            null.append(x["確かめの世界"])
    x = np.arange(len(labs))
    w = 0.38
    bx.bar(x - w / 2, real, w, color="#1f77b4", label="本番")
    bx.bar(x + w / 2, null, w, color="#c9c9c9", label="確かめの世界（学びの印を入れ替え）")
    bx.axhline(T["当てずっぽう"], color="#d62728", ls="--", lw=1, label="当てずっぽう（4 つに 1 つ）")
    bx.set_xticks(x)
    bx.set_xticklabels(labs, fontsize=6.5)
    bx.set_ylim(0, 1)
    bx.set_ylabel("状態の当たり（完了・中断・到着・言及のみ）")
    bx.set_title("別の題材の 24 文で学んだ状態の言い方", fontsize=10)
    bx.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
