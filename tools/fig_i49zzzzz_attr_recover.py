"""I49zzzzz 段 5 の図: 一致が消えた物を、語板の属性の近さから取り戻せるか（run155 の開発）。

片側に決まる 16 会話の、当たり・誤った対象・保留。元の版と言い換えの版で、基準（和）・属性を足した読み方・属性を入れ替えた対照 3 つを並べる。

python tools/fig_i49zzzzz_attr_recover.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_attr_recover.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

from fig_i49zzzzz_paraphrase import stack  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NAMES = (("基準（和）", "基準（今の和）"), ("和＋物の属性", "和＋物の属性の近さ"), ("和＋物の属性・入れ替えの対照 1", "　対照 1（属性を入れ替え）"),
         ("和＋物の属性・入れ替えの対照 2", "　対照 2"), ("和＋物の属性・入れ替えの対照 3", "　対照 3"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_attr_recover.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))["run155_開発"]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 4.4), sharey=True)
    for ax, key, title in ((axes[0], "元の版（run153 の 24 会話）", "元の版"), (axes[1], "言い換えの版（run154 の 24 会話）", "言い換えの版")):
        m = d[key]["読み方ごと"]
        stack(ax, [(lab, m[n]["片側に決まる会話"]) for n, lab in NAMES])
        ax.set_xlim(0, 16)
        ax.set_xlabel("片側に決まる 16 会話")
        ax.set_title(title, fontsize=10)
    axes[0].legend(fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(1.0, -0.36), ncol=3)
    fig.suptitle("run155（開発）: どちらの日誌にも完全一致しない返事の物を、語板の属性の近さで比べて 1 点足す。上がり幅は、属性を入れ替えた対照の幅の中", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
