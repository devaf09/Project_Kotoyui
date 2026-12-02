"""I49zzzzz 段 8 の開発比べの図: 中身で読む所を選ぶ（新しい対 10 行、掲示板 #154）。

方式ごとに、介入の前後の移り（保留→正解・誤対象→正解・保留→誤対象・正解→保留・正解→誤対象）と、正しい発話を選べた数・不要な追加を並べる。

python tools/fig_i49zzzzz_reread_select.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_reread_select.png]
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
KEY = "段8_中身で選ぶ開発比べ"
SHORT = ("① 直ちに", "② 再読（一度だけ数える）", "③ 最近の未読", "④ 中身で選ぶ", "③' 参照")
GOOD = (("保留→正解", "#5b4a8a"), ("誤対象→正解", "#8e86b5"))
BAD = (("保留→誤対象", "#c0504d"), ("正解→保留", "#e8a09a"), ("正解→誤対象", "#8b2e2b"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_reread_select.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]["新しい対"]
    methods = list(run)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw=dict(width_ratios=(1.5, 1)))
    for i, m in enumerate(methods):
        c = run[m]
        b = 0
        for k, col in GOOD:
            ax.bar(i, c[k], 0.6, bottom=b, color=col, label=k if i == 0 else None)
            b += c[k]
        b = 0
        for k, col in BAD:
            ax.bar(i, -c[k], 0.6, bottom=-b, color=col, label=k if i == 0 else None)
            b += c[k]
        ax.text(i, 8.6, f"当たり {c['当たり']}・保留 {c['保留']}\n誤対象 {c['誤対象']}", ha="center", fontsize=8)
    ax.axhline(0, color="#444", lw=0.8)
    ax.set_xticks(range(len(methods)))
    ax.set_xticklabels(SHORT, fontsize=8.5)
    ax.set_ylim(-4.5, 10)
    ax.set_ylabel("行の数（上 = 良くなった、下 = 悪くなった）")
    ax.set_title("① からの移り（新しい対 10 行）", fontsize=11)
    ax.legend(fontsize=8, loc="upper center", ncol=5, bbox_to_anchor=(0.5, -0.1))
    w = 0.38
    for i, m in enumerate(methods):
        c = run[m]
        bx.bar(i - w / 2, c["正しい発話を選べた"], w, color="#5b4a8a", label="正しい発話を選べた" if i == 0 else None)
        bx.bar(i + w / 2, c["不要な追加"], w, color="#c0504d", label="不要な追加" if i == 0 else None)
        bx.text(i, 10.4, f"足した {c['読んで足した件数']}\n調べた {c['選ぶために調べた件数']}", ha="center", fontsize=7.5)
    bx.set_xticks(range(len(methods)))
    bx.set_xticklabels([s.split("（")[0] for s in SHORT], fontsize=8)
    bx.set_ylim(0, 12)
    bx.set_title("選んだ発話（10 行）", fontsize=11)
    bx.legend(fontsize=8, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("中身で読み直す所を選ぶ（根拠は発話ごとに一度だけ数える、掲示板 #154）", fontsize=12)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
