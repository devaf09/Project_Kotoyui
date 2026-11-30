"""I49zzzq（run105）の図: 人の印を使わずに通した形の、対の両方当たり。合図を替えた対と v3、半減期 2 つ、本番と印を混ぜた世界。

python tools/fig_i49zzzq_chain.py [--numbers docs/numbers/i49zzzq.json] [--out docs/images/i49zzzq_chain.png]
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
NAMES = ("つなぐ\n文の重なり\n（人の印無し）", "つなぐ\n人の印の\n結び付き", "じかの重なり\n（状態の言い方\nを通さない）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzq.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzq_chain.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run105_つないだ形"]
    fig, axs = plt.subplots(1, 4, figsize=(15, 4.4), sharey=True)
    x = np.arange(3)
    w = 0.38
    k = 0
    for tb in ("合図を替えた対", "v3"):
        for hk in ("半減期 無し", "半減期 2 行"):
            ax = axs[k]
            k += 1
            ax.bar(x - w / 2, [r["両方当たり"] for r in d[tb][hk]["本番"]], w, color="#2ca02c", label="本番")
            ax.bar(x + w / 2, [r["両方当たり"] for r in d[tb][hk]["混ぜる"]], w, color="#c9c9c9", label="学びの印を混ぜた世界")
            ax.set_xticks(x)
            ax.set_xticklabels(NAMES, fontsize=7.5)
            ax.set_ylim(0, 12)
            ax.set_title(f"{tb}・{hk}", fontsize=10)
    axs[0].set_ylabel("両方に当たった対の数（12 対）")
    axs[0].legend(fontsize=8, loc="upper left")
    fig.suptitle("人の印を使わずに通した形: 12 対の内 5〜7。じかの重なり（3〜4）との差は小さい", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
