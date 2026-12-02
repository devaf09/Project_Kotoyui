"""I49zzzzz 段 9 の続きの図（掲示板 #164）: 解釈の変更と、その変更を成功と数える経験の確定を分ける。

左: 初日の更新 3 件（正しい更新 2・誤更新 1）× 後報 6 種 の判定（参照 / 自力）。右: 世界 3 × 方式 4 の翌日（8 会話）の正答・誤対象・手数。

python tools/fig_i49zzzzz_reflect_confirm.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_reflect_confirm.png]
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
KEY = "段9_経験の確定を後報で（#164）"
COL = {"支持": "#5b4a8a", "反証": "#c0504d", "未確認": "#e6e3ef"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_reflect_confirm.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    run = json.load(open(a.numbers, encoding="utf-8"))[KEY]
    rows = run["対照の表"]
    recs = list(dict.fromkeys(r["記録"] for r in rows))
    kinds = list(dict.fromkeys(r["後報"] for r in rows))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw=dict(width_ratios=(1.25, 1)))
    for i, rec in enumerate(recs):
        for j, k in enumerate(kinds):
            r = next(x for x in rows if x["記録"] == rec and x["後報"] == k)
            for h, col in enumerate(("参照", "自力")):
                v = r[col][0]
                x, y = j, i * 2 + h
                ax.add_patch(plt.Rectangle((x - 0.45, y - 0.42), 0.9, 0.84, color=COL[v]))
                ax.text(x, y, v, ha="center", va="center", fontsize=8, color="white" if v != "未確認" else "black")
    ax.set_xlim(-0.6, len(kinds) - 0.4)
    ax.set_ylim(len(recs) * 2 - 0.5, -0.6)
    ax.set_xticks(range(len(kinds)))
    ax.set_xticklabels(kinds, fontsize=8, rotation=20)
    upd = {r["記録"]: r["更新"] for r in rows}
    ax.set_yticks(range(len(recs) * 2))
    ax.set_yticklabels([f"{rec}（{upd[rec]}）・{c}" for rec in recs for c in ("参照", "自力")], fontsize=8)
    ax.set_title("初日の更新に付けた後報の判定", fontsize=11)
    nx = run["翌日"]
    keys = list(nx)
    ys = range(len(keys))
    bx.barh([y - 0.2 for y in ys], [nx[k]["翌日"]["正答"] for k in keys], 0.38, color="#8e86b5", label="正答（8 中）")
    bx.barh([y + 0.2 for y in ys], [nx[k]["翌日"]["誤対象"] for k in keys], 0.38, color="#c0504d", label="誤対象")
    for y, k in zip(ys, keys):
        n = nx[k]["翌日"]
        bx.text(8.2, y, f"手数 {n['手数']}・壊した {n['壊した']}・不要 {n['不要な再読']}", va="center", fontsize=7.5)
    bx.set_yticks(list(ys))
    bx.set_yticklabels([k.replace(" / ", "\n") for k in keys], fontsize=7)
    bx.invert_yaxis()
    bx.set_xlim(0, 13)
    bx.set_title("翌日（世界 × 方式）", fontsize=11)
    bx.legend(fontsize=8, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("変更と、変更を成功と数える経験を分ける（掲示板 #164、作り物）", fontsize=12)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
