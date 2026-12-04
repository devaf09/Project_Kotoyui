"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #220、固定点 = #221）: 役を外から渡した時、貸し手を保存して取り出せるか（150 節、作り物。上限確認）。

使う部品は I49zzt の既存の 3 席（誰が・何を・どうする）だけ。借り手の席は足さない。文から席を決める所は無く、正しい 3 つ組を外から渡す。
小例は研究担当が固定した 2 文（貸し手と借り手を入れ替えた対）で、掲示板に有る（リポジトリには入れない。外の JSON を渡し、ここには 候補 1・候補 2 と数だけ）。
版ごとに 1 件を別々の空の試験記憶に登録し、読む時は（何を・どうする）だけを渡して、貸し手の候補 2 人（順は固定）の点を読む。
  数える形（TripleCount）: 登録 1 回。位相は動かさない。
  動かす形（TripleNudge）: 登録の前に 1 回読む。その後、既存の learn を外れが 0 に成るまで（上限 20 回）呼び、もう 1 回読む。
追加の診断: 2 件を同じ試験記憶に登録して同じ手掛かりで読む（貸し手が 2 人居る問い。単一の正答率には入れない）。
点が完全に等しければ同点（部品の中の「先の候補を取る」決まりは使わない）。乱数なし。本体には組み込まない。
成功が示すのは、外から渡した役を保存して取り出せた事までで、文から役を読めた事ではない。
"""
from __future__ import annotations

import json

import i49zzt_triple as T

DIMS = 1024
LIMIT = 20
FORMS = ("数える形", "動かす形")


def _read(model, tri, cands):
    r = model.ask(0, (None, tri[1], tri[2]), cands)["点"]
    return [float(r[c]) for c in cands]


def _kind(pts, want):
    if pts[0] == pts[1]:
        return "同点"
    return "正答" if (0 if pts[0] > pts[1] else 1) == want else "誤答"


def _make(form):
    return T.TripleCount(DIMS) if form == FORMS[0] else T.TripleNudge(DIMS)


def _learn(form, model, tri, cands):
    """→ learn を呼んだ回数、外れが出た回数。"""
    if form == FORMS[0]:
        model.learn(tri)
        return 1, 0
    calls = misses = 0
    while calls < LIMIT:
        calls += 1
        m = model.learn(tri, cands)
        misses += m > 0
        if m == 0:
            break
    return calls, misses


def measure(data):
    cands = list(data["候補"])
    label = {c: f"候補 {i + 1}" for i, c in enumerate(cands)}
    out = dict(次元=DIMS, 候補の数=2, 目安="均等に選ぶと各版 1/2、全体は 1 対", 版ごと={}, 同じ記憶に 2 件={}, まとめ={})
    for form in FORMS:
        rows = {}
        for name, tri in data["三つ組"].items():
            want = cands.index(tri[0])
            model = _make(form)
            before = _read(model, tri, cands) if form == FORMS[1] else None
            calls, misses = _learn(form, model, tri, cands)
            pts = _read(model, tri, cands)
            rows[name] = dict(登録した貸し手=label[tri[0]], 登録の前の点=before, 登録の後の点=pts, 区分=_kind(pts, want), learn_を呼んだ回数=calls, 外れが出た回数=misses)
        out["版ごと"][form] = rows
        out["まとめ"][form] = dict(正答=sum(r["区分"] == "正答" for r in rows.values()), 同点=sum(r["区分"] == "同点" for r in rows.values()),
                                 両方向で切り替わった=all(r["区分"] == "正答" for r in rows.values()))
        model = _make(form)
        tris = list(data["三つ組"].values())
        if form == FORMS[0]:
            for tri in tris:
                model.learn(tri)
            rounds, misses = 1, 0
        else:
            rounds = misses = 0
            while rounds < LIMIT:
                rounds += 1
                m = sum(model.learn(tri, cands) for tri in tris)
                misses += m > 0
                if m == 0:
                    break
        pts = _read(model, tris[0], cands)
        out["同じ記憶に 2 件"][form] = dict(点=pts, 同点=pts[0] == pts[1], 差=pts[0] - pts[1], 回した回数=rounds, 外れが出た回数=misses, 貸し手の席に登録された語の数=len(model.ix[0]))
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
