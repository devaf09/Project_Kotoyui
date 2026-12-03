"""I49zzzzz 段 8 の続きの図（run166、掲示板 #158）: 4 対 8 会話で、正しい返事の点 − 別の返事の点（方式ごと）。

正なら正しい返事を選び、負なら別件を選んだ。② は返事の文が同じなので、対の 2 版で符号が逆に成る（片版だけ当たる）。

python tools/fig_i49zzzzz_reread_context.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_reread_context.png]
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
WAVE = (("② 返事の中身", "#c0504d"), ("③ 状況の波", "#5b4a8a"), ("④ 対照: 状況の波を入れ替え", "#b9b3d6"))
WORD = "⑤ 語の一致（文字の二つ組）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_reread_context.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))["run166"]
    rows = run["行ごと"]
    ids = sorted(rows)

    def margin(k, m):
        t = str(rows[k]["正しい返事の番号"])
        o = "6" if t == "3" else "3"
        return rows[k]["点"][m][t] - rows[k]["点"][m][o]

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw=dict(width_ratios=(1.6, 1)))
    w = 0.27
    for j, (m, col) in enumerate(WAVE):
        ax.bar([i + (j - 1) * w for i in range(len(ids))], [margin(k, m) for k in ids], w * 0.92, color=col, label=f"{m}（両版 {run['両版の当たり_対ごと'][m]}）")
    ax.axhline(0, color="#444", lw=0.8)
    ax.set_xticks(range(len(ids)))
    ax.set_xticklabels(ids)
    ax.set_ylabel("正しい返事の点 − 別の返事の点（波の近さ）")
    ax.set_title("波の方式（正 = 正しい返事を選んだ）", fontsize=11)
    ax.legend(fontsize=8, loc="upper center", ncol=1, bbox_to_anchor=(0.5, -0.1))
    bx.bar(range(len(ids)), [margin(k, WORD) for k in ids], 0.6, color="#8e86b5")
    bx.axhline(0, color="#444", lw=0.8)
    bx.set_xticks(range(len(ids)))
    bx.set_xticklabels(ids)
    bx.set_ylabel("共通する文字の二つ組の数の差")
    bx.set_title(f"{WORD}（両版 {run['両版の当たり_対ごと'][WORD]}）", fontsize=11)
    fig.suptitle("今の問いへの返事を選ぶ: 4 対 8 会話（run166、掲示板 #158。① は全部保留）", fontsize=12)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
