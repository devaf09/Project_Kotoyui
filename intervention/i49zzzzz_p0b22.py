"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #284）: 出来事の中の照応を外から渡した時、別の物・別の名前の経験を関係で引けるか（166 節、上限診断）。

資料: 165 節の過去 2 例と未知 A・B。人が各事例に、1 回目・2 回目に入口を通った物の個体 ID だけを注記する（本文からの出来事と照応先の選び出しは人が済ませた）。
ID は物の種類ではなく個体で、事例をまたいで別々の名前。「同じ／別」のラベル・正しい過去・結果の印は渡さない。
① 数値参照: 事例ごとに 2 つの ID が等しいか（1 / 0）を出し、未知と型が同じ過去を選ぶ（差の絶対値が最小）。
② 記号の鍵: 既存の決定的な文字の鍵（i49zzzzz_reread_context.wave）を各 ID に作り、事例ごとに 2 つの鍵の正規化内積の実部（near）を読み、
   そのスカラーの差の絶対値が最小の過去を選ぶ。しきい値と学習は無し。最小が同点なら保留。
検算: 全 ID を出現の対応だけ保って別の未使用 ID に一度置き換え、選択と順位が保たれるか。異なる ID の鍵が同じになっていないか（近さが 1 でないか）。
文から指示対象を取り出せた事にも、波が数値参照を上回った事にもならない。乱数なし。ID は作り物の記号で、文は外の物。
"""
from __future__ import annotations

import json

import i49zzzzz_reread_context as C

DIMS = C.DIMS
HOLD = "保留"


def same_num(ids):
    return 1.0 if ids[0] == ids[1] else 0.0


def same_key(ids):
    return C.near(C.wave(ids[0], DIMS), C.wave(ids[1], DIMS), DIMS)


def pick(u, past, f):
    su = f(u)
    d = {k: abs(su - f(v)) for k, v in past.items()}
    best = min(d.values())
    tops = sorted(k for k, x in d.items() if x == best)
    return dict(事例内の値=round(su, 6), 過去との距離={k: round(x, 6) for k, x in d.items()}, 選んだ過去=tops[0] if len(tops) == 1 else HOLD)


def run_once(ann, right):
    past, unknown = ann["過去"], ann["未知"]
    out = {}
    for name, f in (("① 数値参照", same_num), ("② 記号の鍵", same_key)):
        rows = {}
        for u, ids in unknown.items():
            p = pick(ids, past, f)
            r = right[u]
            other = [k for k in past if k != r][0]
            p.update(正しい過去=r, 成否=p["選んだ過去"] == r, 正しい過去との距離=p["過去との距離"][r],
                     競合との差=round(p["過去との距離"][other] - p["過去との距離"][r], 6))
            rows[u] = p
        out[name] = dict(過去の事例内の値={k: round(f(v), 6) for k, v in past.items()}, 未知=rows)
    allids = sorted({i for grp in (past, unknown) for ids in grp.values() for i in ids})
    keys = {i: C.wave(i, DIMS) for i in allids}
    diff = [C.near(keys[a], keys[b], DIMS) for x, a in enumerate(allids) for b in allids[x + 1:]]
    out["異なる ID の鍵の近さ"] = {"組": len(diff), "一番大きい値": round(max(diff), 6), "一番小さい値": round(min(diff), 6), "近さが 1 の組": sum(v >= 1.0 - 1e-6 for v in diff)}
    return out


def run(spec):
    a = run_once(spec["注記"], spec["正しい過去の事例"])
    b = run_once(spec["置き換えた注記"], spec["正しい過去の事例"])
    keep = {m: all(a[m]["未知"][u]["選んだ過去"] == b[m]["未知"][u]["選んだ過去"] for u in a[m]["未知"]) for m in ("① 数値参照", "② 記号の鍵")}
    return {"元の ID": a, "置き換えた ID": b, "置き換えで選択が保たれた": keep}


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(run(s), ensure_ascii=False, indent=1))
