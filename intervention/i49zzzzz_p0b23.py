"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #287）: 人の補助を一段外し、個体 ID の代わりに本文の名詞句をそのまま渡すと、166 節と同じ算式で何が起きるか（167 節、開発診断）。

資料: 165 節の 4 事例。人は対象の 2 回の出来事の位置だけを指定し、各回で通った物を指す本文の表現をそのまま抜き出す
（個体 ID への統一・代名詞の置き換え・辞書での言い直しはしない）。省略されて明示の範囲が無い時は欠測。
読み方は 166 節と同じ: 事例内で 2 つの表現の値を出し、未知と過去の値の差の絶対値が最小の過去を選ぶ。最小が同点なら保留。
値 = (1) 表記の完全一致（1 / 0）、(2) 既存 S の鍵の正規化内積の実部。鍵が退化する（二つ組が無い）時は欠測として書き、別の表記は足さない。
出来事と名詞句の抽出を人が済ませた開発診断で、本文で同じ個体かを読み分けたとは採点しない。乱数なし。文は外の物。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b22 as B22
import i49zzzzz_reread_context as C

HOLD = B22.HOLD
MISSING = "欠測"


def degenerate(x):
    return len("".join(x.split())) < 2


def exact(pair):
    return 1.0 if pair[0] == pair[1] else 0.0


def run_once(spans, right, f):
    past, unknown = spans["過去"], spans["未知"]
    bad = sorted(k for grp in (past, unknown) for k, v in grp.items() if any(not x or degenerate(x) for x in v))
    if bad:
        return dict(欠測の事例=bad)
    rows = {}
    for u, pair in unknown.items():
        p = B22.pick(pair, past, f)
        r = right[u]
        other = [k for k in past if k != r][0]
        p.update(正しい過去=r, 成否=p["選んだ過去"] == r, 正しい過去との距離=p["過去との距離"][r],
                 競合との差=round(p["過去との距離"][other] - p["過去との距離"][r], 6))
        rows[u] = p
    return dict(過去の事例内の値={k: round(f(v), 6) for k, v in past.items()}, 未知=rows)


def run(spans, ids, right):
    out = {}
    for name, f in (("表記の完全一致", exact), ("S の鍵の内積", B22.same_key)):
        out[name] = {"本文の名詞句": run_once(spans, right, f), "個体 ID（166 節）": run_once(ids, right, f)}
    out["切り替わり"] = {n: {k: (v["未知"]["A"]["選んだ過去"] != v["未知"]["B"]["選んだ過去"]) if "未知" in v else None for k, v in x.items()} for n, x in out.items()}
    return out


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(run(s["抜き出し"], s["個体 ID"], s["正しい過去の事例"]), ensure_ascii=False, indent=1))
