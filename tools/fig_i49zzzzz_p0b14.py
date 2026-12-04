"""I49zzzzz P0-B の続きの図（掲示板 #253、固定点 #254）: 第二段の 4 つの問いで、根拠の行 05 と、04・08 の点。

python tools/fig_i49zzzzz_p0b14.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b14.png]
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
KEY = "P0-B_尋ね直して離れた根拠に届くか（#253）"
COLORS = {"05": "#5b4a8a", "04": "#c9a04a", "08": "#b5443a"}
QNAME = {"a": "(a) 首位の行の全文", "b": "(b) 問いの未解決部分", "c": "(c) 明記された対象", "d": "(d) 対象 + 未解決部分"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b14.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    for ax, col in zip(axes, res["検索器"]):
        x = res["結果"][col]
        for k, q in enumerate(res["第二段の問い"]):
            st = x["第2回"][q]["段"][0]
            for j, w in enumerate(res["見る行"]):
                v = st["点"][w]
                rng = st["見る行の順位の範囲"][w]
                rk = f"{rng[0]}" if rng[0] == rng[1] else f"{rng[0]}〜{rng[1]}"
                ax.bar(k + (j - 1) * 0.26, v, 0.24, color=COLORS[w], label=(f"行 {w}" + ("（根拠）" if w in res["根拠"] else "")) if k == 0 else None)
                ax.text(k + (j - 1) * 0.26, max(v, 0.0), f"{rk} 位", ha="center", va="bottom", fontsize=8, rotation=90)
            y = x["第2回"][q]
            ok = ("そろう" if len(st["首位"]) < 4 else "そろう（全部返しただけ）") if y["根拠が全部そろった"] else "そろわない"
            ax.text(k, -0.14, f"首位 {'・'.join(st['首位']) if len(st['首位']) < 4 else str(len(st['首位'])) + ' 行が同点'}\n根拠 {ok}", ha="center", va="top", fontsize=8.5, transform=ax.get_xaxis_transform())
        ax.axhline(0, color="#666666", linewidth=0.8)
        ax.set_xticks(range(len(res["第二段の問い"])))
        ax.set_xticklabels([QNAME[q] for q in res["第二段の問い"]], fontsize=9)
        ax.set_title(f"{col.split(' ')[1]}: 第一段の首位は 06。第二段（06 を除く 15 行）の点と順位", fontsize=10)
        ax.legend(fontsize=9, loc="upper right")
        lo = min(min(x["第2回"][q]["段"][0]["点"][w] for w in res["見る行"]) for q in res["第二段の問い"])
        ax.set_ylim(min(0.0, lo * 1.5), max(max(x["第2回"][q]["段"][0]["点"][w] for w in res["見る行"]) for q in res["第二段の問い"]) * 1.3)
    fig.suptitle("尋ね直すと離れた根拠 05 に届くか（人が第二段の問いを組んだ開発診断、名詞の版・問い A だけ）", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
