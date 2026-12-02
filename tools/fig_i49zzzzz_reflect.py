"""I49zzzzz 段 9 の下調べの図: 休止中の振り返り（作り物 2 日分、掲示板 #159）。

左: 初日の記録 6 件が振り返りでどう成ったか（方式ごと）。右: 翌日 8 会話の当たり・取り違えと、読み直しの内訳・手数。

python tools/fig_i49zzzzz_reflect.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_reflect.png]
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
KEY = "段9_休止中の振り返り_小さい作り物"
SHORT = ("① 振り返りなし", "② 過去だけ直す", "③ 直す + 経験")
PAST = (("正しいまま保てた", "#8e86b5"), ("正しい修正", "#5b4a8a"), ("未確定を保てた", "#c9c4de"), ("誤修正", "#c0504d"), ("誤りのまま", "#e8a09a"))
NEXT = (("有益な再読", "#5b4a8a"), ("不要な再読", "#c9c4de"), ("有害な再読", "#c0504d"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_reflect.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    ms = [k for k in run if k != "注"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 4.6))
    for i, m in enumerate(ms):
        b = 0
        for k, col in PAST:
            v = run[m]["過去"][k]
            ax.barh(i, v, left=b, color=col, label=k if i == 0 else None)
            if v:
                ax.text(b + v / 2, i, str(v), ha="center", va="center", fontsize=9, color="white" if col in ("#5b4a8a", "#c0504d") else "black")
            b += v
        ax.text(6.1, i, f"手数 {run[m]['過去']['振り返りの手数']}", va="center", fontsize=8)
    ax.set_yticks(range(len(ms)))
    ax.set_yticklabels(SHORT)
    ax.invert_yaxis()
    ax.set_xlim(0, 7.2)
    ax.set_xlabel("初日の記録（6 件）")
    ax.set_title("休止中の振り返りの後の初日の記録", fontsize=11)
    ax.legend(fontsize=8, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.14))
    w = 0.38
    for i, m in enumerate(ms):
        n = run[m]["翌日"]
        bx.bar(i - w / 2, n["当たり"], w, color="#8e86b5", label="当たり（8 中）" if i == 0 else None)
        bx.bar(i - w / 2, n["取り違え"], w, bottom=n["当たり"], color="#c0504d", label="取り違え" if i == 0 else None)
        b = 0
        for k, col in NEXT:
            bx.bar(i + w / 2, n[k], w, bottom=b, color=col, edgecolor="#5b4a8a", linewidth=0.5, label=k if i == 0 else None)
            b += n[k]
        bx.text(i, 8.5, f"読み直す組 {'・'.join(run[m]['翌日に読み直す組'])}\n手数 {n['手数']}", ha="center", fontsize=8)
    bx.set_xticks(range(len(ms)))
    bx.set_xticklabels(SHORT)
    bx.set_ylim(0, 9.8)
    bx.set_ylabel("会話の数")
    bx.set_title("翌日（別の作業・別の言い回し、8 会話）", fontsize=11)
    bx.legend(fontsize=8, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("休止中の振り返り: 作り物 2 日分（掲示板 #159、条件は #162 で先に記録）", fontsize=12)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
