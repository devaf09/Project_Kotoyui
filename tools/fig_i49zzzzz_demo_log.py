"""I49zzzzz 段 5 の下調べの図: 実演日誌で教えた物・動作を、対の返事から読み出す（run152 の開発）。

左: 両方の版で正解した対（6 対中）。日誌を正しい作業に結んだ時と、作業札を入れ替えた対照。右: どちらにも合う版で保留できた数（6 会話中）。

python tools/fig_i49zzzzz_demo_log.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--key <numbers の鍵の頭>] [--out docs/images/i49zzzzz_demo_log.png]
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
MEMS = (("自動（日誌の本文）", "日誌の本文から"), ("上限（書き添えた句）", "書き添えた句から"))
KINDS = (("物と動作と組の和", "和"), ("物だけ", "物"), ("動作だけ", "動作"), ("組だけ", "組"))
SWAP = "作業札の入れ替え"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--key", default="run152_開発（")
    ap.add_argument("--title", default="run152（開発）: run151 の 6 対に、作業ごと 4 つの短い日誌を経験として渡す。run151 では、どの読み方も 0 / 6 だった")
    ap.add_argument("--pairs", type=int, default=6)
    ap.add_argument("--agree", action="store_true", help="追加の比較（和を物と動作が揃って支える時だけ）も並べる")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_demo_log.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    d = (d[a.key] if a.key in d else next(v for k, v in d.items() if k.startswith(a.key)))["読み方ごと"]
    global KINDS
    if a.agree:
        KINDS = KINDS + (("和を物と動作が揃って支える時だけ", "和が\n揃った時"),)
    labs = [ks for _ in MEMS for _, ks in KINDS]
    names = [f"{m}・{k}" for m, _ in MEMS for k, _ in KINDS]

    def num(n, key):
        return int(str(d[n][key]).split(" / ")[0])
    x = list(range(len(names)))
    fig, axes = plt.subplots(1, 2, figsize=(14.2, 5.0), sharey=True)
    for ax, key, title in ((axes[0], "両方の版で正解した対", f"両方の版で正解した対（{a.pairs} 対中）。和 = 物＋動作＋組"), (axes[1], "どちらにも合う版で保留できた", f"どちらにも合う版で保留できた（{a.pairs} 会話中）")):
        real = [num(n, key) for n in names]
        swap = [num(f"{n}・{SWAP}", key) for n in names]
        ax.bar([v - 0.2 for v in x], real, 0.38, color="#5b4a8a", label="日誌を正しい作業に結ぶ")
        ax.bar([v + 0.2 for v in x], swap, 0.38, color="#cfc8e6", label="対照: 作業札を入れ替える")
        for v, r, s in zip(x, real, swap):
            ax.text(v - 0.2, r + 0.1, str(r), ha="center", fontsize=9)
            ax.text(v + 0.2, s + 0.1, str(s), ha="center", fontsize=9)
        ax.axhline(a.pairs, color="gray", lw=0.8, ls=":")
        ax.axvline(len(KINDS) - 0.5, color="#bbb", lw=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(labs, fontsize=8.5)
        for i, (_, ms) in enumerate(MEMS):
            ax.text((len(KINDS) - 1) / 2 + len(KINDS) * i, -0.17 * (a.pairs + 1.6), f"経験 = {ms}", ha="center", fontsize=9.5)
        ax.set_ylim(0, a.pairs + 1.6)
        ax.set_yticks(range(0, a.pairs + 1, 2))
        ax.set_title(title, fontsize=10)
        ax.legend(fontsize=8, frameon=False, loc="upper right", ncol=2)
    fig.suptitle(a.title, fontsize=10.5)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
