"""I49zzzzz P0-B の続きの図（掲示板 #220、固定点 #221）: 役を外から渡した時の、貸し手の候補 2 人の点。

python tools/fig_i49zzzzz_p0b6.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b6.png]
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
KEY = "P0-B_役を外から渡した上限確認（#220）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b6.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    for ax, form in zip(axes, ("数える形", "動かす形")):
        groups = [("版 1\n（貸し手 = 候補 1）", res["版ごと"][form]["版1"]["登録の後の点"], res["版ごと"][form]["版1"]["区分"]),
                  ("版 2\n（貸し手 = 候補 2）", res["版ごと"][form]["版2"]["登録の後の点"], res["版ごと"][form]["版2"]["区分"]),
                  ("同じ記憶に 2 件\n（貸し手が 2 人。採点しない）", res["同じ記憶に二件"][form]["点"], "同点" if res["同じ記憶に二件"][form]["同点"] else f"差 {res['同じ記憶に二件'][form]['差']:.3f}")]
        top = max(max(p) for _, p, _ in groups)
        for x, (_, pts, mark) in enumerate(groups):
            for k, (p, color) in enumerate(zip(pts, ("#5b4a8a", "#c9a04a"))):
                ax.bar(x + (k - 0.5) * 0.36, p, 0.32, color=color, label=f"候補 {k + 1}" if x == 0 else None)
                ax.text(x + (k - 0.5) * 0.36, max(p, 0) + top * 0.02, f"{p:.3g}", ha="center", fontsize=8.5)
            ax.text(x, top * 1.17, mark, ha="center", fontsize=9.5, color="#333333" if mark == "正答" else "#b5443a")
        ax.axhline(0, color="#333333", lw=0.8)
        ax.set_xticks(range(3))
        ax.set_xticklabels([g[0] for g in groups], fontsize=8.5)
        ax.set_ylim(min(-0.2 * top, -top * 1.1 if form == "動かす形" else 0), top * 1.3)
        ax.set_ylabel("貸し手の候補の点", fontsize=8.5)
        calls = res["版ごと"][form]["版1"]["learn_を呼んだ回数"]
        ax.set_title(f"{form}（登録の learn {calls} 回）: 両方向で切り替わった = {'はい' if res['まとめ'][form]['両方向で切り替わった'] else 'いいえ'}", fontsize=9.5)
        ax.legend(fontsize=8, loc="center right")
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("役を外から渡した時、貸し手を保存して取り出せるか（掲示板 #220、固定点 #221。作り物、1 対、上限確認。文から役を読んだのではない）", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
