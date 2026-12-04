"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #226、固定点 = #227）: 検索で選んだ行の参照を、役の読み出しまで保てるか（152 節、作り物。試験用の接続）。

既存の部品だけをつなぐ: 行の検索 = 148 節の (ア) S と (ウ) G。役の記憶 = 150 節の I49zzt の数える形。
行 ID ごとに独立の記憶を用意し、貸与の記録が有る行にだけ、手で与えた 3 席（誰が・何を・どうする）を登録する。それ以外の行は「該当記録なし」。
読む時は、検索で単独首位に成った行 ID の記憶からだけ読む。検索同点は同点保留で終わり。選んだ行に記録が無ければ該当記録なしで終わり。
貸し手が登録されている行だけに候補を絞ったり、次点に移ったりはしない。正解の行 ID は採点だけに使う。
文からの抽出と問いの解析の代わりに、3 席と手掛かり（何を・どうする）を外から与えた条件。文と名前は研究担当の物で、リポジトリには入れない（行 ID・候補 1〜3 と数だけ）。
条件: 148 節の遠・競合有の問い 1、149 節の問い 3、149 節の順の対（U→F→V、V→F→U）の問い 1。根拠の行と人名は別に採点する。乱数なし。
"""
from __future__ import annotations

import json

import i49zzt_triple as T
import i49zzzzz_p0b4 as B4

DIMS = 1024
COLS = B4.COLS[:2]
GIVEN = "対照: 正解の行を外から渡す"


def _memories(rows, records):
    mem = {}
    for i, _ in rows:
        if i in records:
            m = T.TripleCount(DIMS)
            m.learn(tuple(records[i]))
            mem[i] = m
    return mem


def _person(mem, row, cue, cands):
    """→ (出力, 点)。出力 = 候補の番号 / '該当記録なし' / '同点保留（人物）'。"""
    if row not in mem:
        return "該当記録なし", None
    r = mem[row].ask(0, (None, cue[0], cue[1]), cands)["点"]
    pts = [float(r[c]) for c in cands]
    top = max(pts)
    hit = [k for k, p in enumerate(pts) if p == top]
    return (f"候補 {hit[0] + 1}" if len(hit) == 1 else "同点保留（人物）"), pts


def _trace(col, rows, query, mem, through, right_row):
    cands, cue = list(through["候補"]), through["手掛かり"]
    want = f"候補 {cands.index(through['記録'][right_row][0]) + 1}"
    if col == GIVEN:
        tops, picked = [right_row], right_row
    else:
        sc = B4.scores(col, rows, query, None)
        top = max(sc.values())
        tops = [i for i, v in sc.items() if v == top]
        picked = tops[0] if len(tops) == 1 else None
    if picked is None:
        used, out, pts = None, "同点保留（検索）", None
    else:
        used = picked
        out, pts = _person(mem, picked, cue, cands)
    return dict(首位の集合=tops[:5], 首位の数=len(tops), 選んだ行=picked, 参照した記憶の行=used if out not in ("同点保留（検索）", "該当記録なし") else None, 出力=out, 人物の点=pts,
                正解の行=right_row, 正解の人物=want, 根拠の行が正しい=picked == right_row, 人名が正しい=out == want)


def measure(data, extra, through):
    out = dict(候補の行=302, 人物の候補=3, 目安="無作為な単独選択なら行 1/302・人物 1/3（保留を含む実装の期待値とは別）", 条件={}, まとめ={})
    f = [(f"F{i + 1:03d}", x) for i, x in enumerate(data["F"])]
    books = {"遠・競合有・問い1": (B4.book(data, B4.DIST[1], B4.RIVAL[1]), data["問い"]["問い1"], "T"),
             "遠・競合有・問い3": (B4.book(data, B4.DIST[1], B4.RIVAL[1]), extra["問い3"], "T"),
             "U→F→V・問い1": ([("U", extra["U"])] + f + [("V", extra["V"])], data["問い"]["問い1"], "U"),
             "V→F→U・問い1": ([("V", extra["V"])] + f + [("U", extra["U"])], data["問い"]["問い1"], "V")}
    for name, (rows, q, right) in books.items():
        assert len(rows) == 302
        mem = _memories(rows, through["記録"])
        out["条件"][name] = dict(貸与の記録が有る行=sorted(mem), **{col: _trace(col, rows, q, mem, through, right) for col in COLS + (GIVEN,)})
    for col in COLS + (GIVEN,):
        sel = [v[col] for v in out["条件"].values()]
        out["まとめ"][col] = dict(根拠の行が正しい=sum(v["根拠の行が正しい"] for v in sel), 人名が正しい=sum(v["人名が正しい"] for v in sel),
                               同点保留=sum(v["出力"].startswith("同点保留") for v in sel), 該当記録なし=sum(v["出力"] == "該当記録なし" for v in sel), 条件の数=len(sel))
    return out


if __name__ == "__main__":
    import sys
    a = [json.load(open(p, encoding="utf-8")) for p in sys.argv[1:4]]
    print(json.dumps(measure(*a), ensure_ascii=False, indent=1))
