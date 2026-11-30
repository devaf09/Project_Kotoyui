"""I49zzzm（run94・95）の図: 数えから学んだ「後にも残る」重みを強めるほど、「場所を言っただけ」の当たりが下がる事と、助詞ごとの残る割合。

python tools/fig_i49zzzm.py [--numbers docs/numbers/i49zzzm.json] [--out docs/images/i49zzzm.png]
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
COL = {"前の行だけ": "#999999", "履歴の全部": "#d62728", "束を引く": "#2ca02c"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzm.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzm.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    P = d["重み"]
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.4))
    for ax, key, title in ((axs[0], "v2_場所名だけ出る", "v2 の「場所名だけ出る」（50 問）"), (axs[1], "v2_全体", "v2 の全体（200 問）")):
        for name, ys in d[key].items():
            ax.plot(range(len(P)), ys, "-o", color=COL[name], ms=4, label=name)
        if key == "v2_全体":
            for name, ys in d["v2_全体_対照"].items():
                ax.plot(range(len(P)), ys, ":", color=COL[name], lw=1.2)
            ax.plot([], [], ":", color="k", lw=1.2, label="点線: 遠い文で数えた対照")
        ax.axhline(0.5, color="k", lw=0.6, ls=":")
        ax.set_xticks(range(len(P)))
        ax.set_xticklabels([str(p) for p in P])
        ax.set_xlabel("重みの強さ（0 は重み無し）")
        ax.set_ylim(0, 1.04)
        ax.set_title(title, fontsize=10)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="lower left")
    axs[0].set_ylabel("当たり")
    h = d["学び"]["助詞ごとの残る割合"]
    ks = list(h)
    axs[2].barh(range(len(ks)), [h[k] for k in ks], color="#1f77b4")
    axs[2].axvline(d["学び"]["全部の割合"], color="k", lw=0.8, ls="--")
    axs[2].set_yticks(range(len(ks)))
    axs[2].set_yticklabels(ks)
    axs[2].invert_yaxis()
    axs[2].set_xlabel("次の 3 文に、同じ名詞がまた出る割合（破線は全部の平均）")
    axs[2].set_title("青空文庫で数えた、助詞ごとの残る割合", fontsize=10)
    fig.suptitle("数えから学んだ「後にも残る」重み: 話題（は・が）は残り、場所（に・で・へ）は残らない。重みを強めるほど「言っただけ」で外れる", fontsize=10.5)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
