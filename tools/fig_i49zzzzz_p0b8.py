"""I49zzzzz P0-B の続きの図（掲示板 #226、固定点 #227）: 検索で選んだ行から役の読み出しまでの通しの表。

python tools/fig_i49zzzzz_p0b8.py [--numbers docs/numbers/i49zzzzz_demo_log.json] [--out docs/images/i49zzzzz_p0b8.png]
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
KEY = "P0-B_検索から役の読み出しまでの通し（#226）"
COLOR = {"正": "#5b4a8a", "誤": "#b5443a", "保留": "#c9a04a", "無し": "#9a9a9a"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--numbers", default=os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "i49zzzzz_p0b8.png"))
    a = ap.parse_args()
    f = os.environ.get("KOTOYUI_FONT")
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
    res = json.load(open(a.numbers, encoding="utf-8"))[KEY]["結果"]
    conds = list(res["条件"])
    cols = [c for c in res["まとめ"]]
    fig, ax = plt.subplots(figsize=(13, 5))
    for y, name in enumerate(conds):
        for x, col in enumerate(cols):
            v = res["条件"][name][col]
            if v["出力"].startswith("同点保留"):
                kind, text = "保留", f"首位 {v['首位の数']} 行が同点\n同点保留"
            elif v["出力"] == "該当記録なし":
                kind, text = "無し", f"行 {v['選んだ行']} を選んだ\n該当記録なし"
            else:
                kind = "正" if v["人名が正しい"] else "誤"
                text = f"行 {v['選んだ行']} → 記憶 {v['参照した記憶の行']} → {v['出力']}\n行 {'正' if v['根拠の行が正しい'] else '誤'}・人名 {'正' if v['人名が正しい'] else '誤'}"
            ax.add_patch(plt.Rectangle((x, 3 - y), 0.96, 0.92, color=COLOR[kind]))
            ax.text(x + 0.48, 3 - y + 0.46, text, ha="center", va="center", fontsize=9.5, color="white")
        r = res["条件"][name][cols[0]]
        ax.text(-0.06, 3 - y + 0.46, f"{name}\n（正解 = 行 {r['正解の行']}・{r['正解の人物']}）", ha="right", va="center", fontsize=9)
    for x, col in enumerate(cols):
        s = res["まとめ"][col]
        ax.text(x + 0.48, 4.1, f"{col}\n行 {s['根拠の行が正しい']} / 4、人名 {s['人名が正しい']} / 4", ha="center", va="bottom", fontsize=9.5)
    ax.set_xlim(-1.25, 3)
    ax.set_ylim(0, 4.7)
    ax.axis("off")
    fig.suptitle("検索で選んだ行の参照を、役の読み出しまで保てるか（掲示板 #226、固定点 #227。試験用の接続、302 行、3 席と手掛かりは外から与えた）", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(a.out, dpi=170)
    print(a.out)


if __name__ == "__main__":
    main()
