"""I49zzzzz 段 9 の続きの図（掲示板 #191、固定点 #192）: 点差の 2 つの欄と、寄与を 1 / 1/2 / 0 にした時の現在の点差。

python tools/fig_i49zzzzz_rollback3.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_rollback3.png]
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
KEY = "段9_点差の二つの欄と寄与の重み（#191）"


def _stack(ax, cols, parts, title):
    bottom = [0] * len(cols)
    for name, color, vals in parts:
        ax.bar(range(len(cols)), vals, 0.6, bottom=bottom, color=color, label=name)
        for i, (b, v) in enumerate(zip(bottom, vals)):
            if v:
                ax.text(i, b + v / 2, str(v), ha="center", va="center", fontsize=8)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, fontsize=8)
    ax.set_ylim(0, 150)
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7.5, loc="upper right", ncol=2)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_rollback3.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    cur, wt = res["点差の二つの欄"], res["重み"]
    vals = list(cur["値"])
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), gridspec_kw=dict(width_ratios=[0.8, 1, 1.7]))
    cls = (("一致", "#c9c4de"), ("大きさだけ違う", "#c9a04a"), ("符号も違う", "#b5443a"), ("現在値 0", "#9a9a9a"))
    _stack(axes[0], [v.replace(" ", "\n", 1) for v in vals], [(n, c, [cur["値"][v]["照合"][n] for v in vals]) for n, c in cls], "変更時の点差と現在の点差の照合（112 状態）")
    sc = (("正しく断定", "#5b4a8a"), ("誤って断定", "#b5443a"), ("確定を避けた", "#c9a04a"), ("採点なし", "#dddddd"))
    cols = ["変更時の点差\n（今の判断）"] + [v.replace(" ", "\n", 1) for v in vals]
    src = [cur["変更時の点差で判断"]] + [cur["値"][v]["現在値で判断"] for v in vals]
    _stack(axes[1], cols, [(n, c, [s[n] for s in src]) for n, c in sc], "どの値で判断するかで変わる採点（112 状態）")
    ax = axes[2]
    kinds = ["入力なし"] + list(wt["基本の後の入力"])
    ws = ("重み 1", "重み 0.5", "重み 0")
    colors = ("#9a9a9a", "#c9a04a", "#5b4a8a")
    for j, w in enumerate(ws):
        v0 = wt["世界"]["基本"][f"自動・{w}"]["現在の点差"]["組1_Q"]
        ys = [v0] + [wt["基本の後の入力"][k][w]["現在の点差"]["組1_Q"] for k in kinds[1:]]
        xs = [i + (j - 1) * 0.27 for i in range(len(kinds))]
        ax.bar(xs, ys, 0.25, color=colors[j], label=w.replace("重み", "寄与"))
        for x, y in zip(xs, ys):
            ax.text(x, y + (0.12 if y >= 0 else -0.32), f"{y:g}", ha="center", fontsize=7.5)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_xticks(range(len(kinds)))
    ax.set_xticklabels([k.replace("・", "\n").replace("による", "\nによる").replace("への", "\nへの") for k in kinds], fontsize=7)
    ax.set_ylim(-4, 4.2)
    ax.text(-0.45, 3.6, "上 = 訂正前の解釈（この世界の正解）", fontsize=8)
    ax.text(-0.45, -3.8, "下 = 誤った訂正の解釈", fontsize=8)
    ax.set_title("反証された根拠の寄与を 1 / 1/2 / 0 にした時の現在の点差（誤った訂正の記録、2 件とも同じ値）", fontsize=10)
    ax.legend(fontsize=8, loc="upper right", ncol=3)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    fig.suptitle("点差の 2 つの欄と、寄与を弱める感度比べ（掲示板 #191、固定点 #192。作り物、一度だけ数えた。1/2 は手置き）", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
