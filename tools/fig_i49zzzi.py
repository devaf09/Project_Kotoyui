"""I49zzzi の図: 読み方ごとの見分け（先 1・4・16 文）。順のままと、並べ替えた世界を並べる。数は docs/numbers/i49zzzi.json。

python tools/fig_i49zzzi.py --in docs/numbers/i49zzzi.json --out docs/images/i49zzzi_ahead.png
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    plt.rcParams["axes.unicode_minus"] = False
    d = json.load(open(a.src, encoding="utf-8"))
    names = list(d["順のまま"]["1"])
    hs = list(d["順のまま"])
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    w = 0.26
    cols = ("#4c78a8", "#f58518", "#54a24b")
    for j, h in enumerate(hs):
        y = [d["順のまま"][h][n]["見分け"] for n in names]
        x = [i + (j - 1) * w for i in range(len(names))]
        ax.barh(x, [v - 0.5 for v in y], height=w, left=0.5, color=cols[j], label=f"先 {h} 文")
        ys = [d["並べ替え"][h][n]["見分け"] for n in names]
        ax.plot(ys, x, "k|", markersize=9, label="並べ替えた世界" if j == 0 else None)
        for xi, v in zip(x, y):
            lab = f"{v:.3f}".lstrip("0")
            if v >= 0.5:
                ax.text(v + 0.003, xi, lab, va="center", fontsize=8)
            else:
                ax.text(v - 0.003, xi, lab, va="center", ha="right", fontsize=8)
    ax.axvline(0.5, color="gray", lw=1)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlim(0.44, 0.66)
    ax.set_xlabel("見分け（本物の続きが、別の所の 99 個より上に来る割合。当てずっぽう .5）")
    ax.set_title("内面の波から、先の文の向きを読めるか（青空文庫 5 作品の平均）")
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(a.out, dpi=170)


if __name__ == "__main__":
    main()
