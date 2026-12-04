"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #223、固定点 = #224）: 正解の行が既知の時、人名の位置が変わっても貸し手を同定できるか（151 節、作り物）。

評価専用の 4 文（貸し手 2 通り × 語順 2 通り。文は掲示板に有り、リポジトリには入れない。外の JSON を渡し、ここには 文の札 A〜D・候補 1・候補 2 と数だけ）。
各文を独立に提示し、候補の順は固定。列:
  先に出た候補（評価専用の比べ）: 行の中で、文字の位置が先の候補を貸し手とする。助詞は見ない。同じ位置なら同点。
  既存の部品・本文から（未評価）: 根拠の行と人名の候補から各候補の点までを、外からの解析なしで出す既存の入口は見付からなかった。
  上限確認（主体を外から渡す）: 150 節と同じ。I49zzt の数える形に、正しい（誰が・何を・どうする）を手で渡して登録し、（何を・どうする）で読む。
対の見方: A/B・C/D = 語順だけ替えても答えが保たれるか。A/D・B/C = 人名の出現順を保ち助詞を交換した時、答えが切り替わるか。
同じ 4 文を使った対照なので、独立な試行の数は増えない。この 4 文に合わせた助詞の規則・学習・重みの調整は無い。乱数なし。本体には組み込まない。
"""
from __future__ import annotations

import json

import i49zzt_triple as T

DIMS = 1024
COLS = ("先に出た候補", "上限確認（主体を外から渡す）")
KEEP = (("A", "B"), ("C", "D"))      # 語順だけ替える（答えは同じ筈）
SWITCH = (("A", "D"), ("B", "C"))    # 出現順を保ち助詞を交換（答えは切り替わる筈）


def first_seen(text, cands):
    pos = [text.find(c) for c in cands]
    pos = [p if p >= 0 else len(text) + 1 for p in pos]
    return None if pos[0] == pos[1] else (0 if pos[0] < pos[1] else 1), pos


def stored(cands, lender, what, verb):
    m = T.TripleCount(DIMS)
    m.learn((lender, what, verb))
    r = m.ask(0, (None, what, verb), cands)["点"]
    pts = [float(r[c]) for c in cands]
    return None if pts[0] == pts[1] else (0 if pts[0] > pts[1] else 1), pts


def measure(data):
    cands = list(data["候補"])
    out = dict(候補の数=2, 目安="均等に選ぶと各文 1/2", 文ごと={}, 対={}, まとめ={}, 既存の部品_本文から="未評価（本文から採点までの入口が見付からない）")
    pick = {c: {} for c in COLS}
    for name, (text, lender) in data["文"].items():
        want = cands.index(lender)
        a, pos = first_seen(text, cands)
        b, pts = stored(cands, lender, data["何を"], data["どうする"])
        pick[COLS[0]][name], pick[COLS[1]][name] = a, b
        kind = lambda p: "同点" if p is None else ("正答" if p == want else "誤答")
        out["文ごと"][name] = {"貸し手": f"候補 {want + 1}", COLS[0]: dict(選んだ=None if a is None else f"候補 {a + 1}", 候補の位置=pos, 区分=kind(a)),
                            COLS[1]: dict(選んだ=None if b is None else f"候補 {b + 1}", 点=pts, 区分=kind(b))}
    for col in COLS:
        p = pick[col]
        out["対"][col] = dict(語順だけ替えて答えが保たれた={f"{x}/{y}": p[x] == p[y] and p[x] is not None for x, y in KEEP},
                             助詞を交換して答えが切り替わった={f"{x}/{y}": p[x] != p[y] and None not in (p[x], p[y]) for x, y in SWITCH})
        out["まとめ"][col] = dict(正答=sum(v[col]["区分"] == "正答" for v in out["文ごと"].values()), 同点=sum(v[col]["区分"] == "同点" for v in out["文ごと"].values()), 文の数=len(data["文"]))
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
