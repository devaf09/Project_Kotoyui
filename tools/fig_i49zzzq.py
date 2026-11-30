"""I49zzzq（run104）の図: 問い掛けから選ぶ形と、決まった選び方（状態の表）の、対の数。合図を替えた対と v3。

python tools/fig_i49zzzq.py [--numbers docs/numbers/i49zzzq.json] [--out docs/images/i49zzzq.png]
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzq.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzq.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.numbers, encoding="utf-8"))
    rows = []
    for tb, nm in (("q12_cues.tsv（合図を替えた対）", "合図を替えた対"), ("scene_items_v3.tsv", "v3")):
        T = d["表"][tb]
        rows.append((f"{nm}: 状態の表（決まった選び方）", T["本番"]["状態の表"]))
        rows.append((f"{nm}: 問い掛けから選ぶ", T["本番"]["問い掛けから選ぶ"]))
        rows.append((f"{nm}: 問い掛けから選ぶ（確かめの世界）", T["確かめの世界"]["問い掛けから選ぶ"]))
    y = np.arange(len(rows))
    both = np.array([r["両方当たり"] for _, r in rows])
    one = np.array([r["片方だけ"] for _, r in rows])
    none = np.array([r["両方外れ"] for _, r in rows])
    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    ax.barh(y, both, color="#2ca02c", label="対の両方に当たり")
    ax.barh(y, one, left=both, color="#c9c9c9", label="片方だけ（いつも同じ候補を選ぶ形）")
    ax.barh(y, none, left=both + one, color="#f4a3a3", label="両方外れ")
    ax.set_yticks(y)
    ax.set_yticklabels([n for n, _ in rows], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 12)
    ax.set_xlabel("対の数（どちらの表も 12 対。状態は人の印のまま）")
    ax.set_title("問い掛けから選ぶ形: 合図を替えた対は 12 の内 4（場所の 4 対だけ。作業の 8 対は 0）。v3 は 11", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.4, -0.16), ncol=3)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
