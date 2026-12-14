"""入口から所在の記録の表へ v0.1（研究担当 #1074、測る側の claude）。文 1 つの解析から、物・場所・日・実行かを取る。

記録の種類（記録・訂正・移動）と訂正の対象の ID は取らない（呼ぶ側が渡す）。取れない物は空のまま返し、埋めない。
  主な述語    文の根が動詞ならそれ。根が名詞（です）なら、根に acl で掛かる動詞。動詞が無ければ出来事なし。
  実行か      主な述語に助動詞「た」が付けば 実行。付かなければ 実行でない（予定・未完了。表には入れない）。
              v0.2: 主な述語に直接付く否定の助動詞（見出し語 ぬ・ない）が在れば、「た」が在っても 実行でない。見付けた否定は「否定」に残す。
              ほかの語（従属の述語など）に付く否定は見ない。read(toks, neg=False) で v0.1 と同じ判定に戻せる（比べ用）。
  物          主な述語に obj で掛かる名詞の句、無ければ nsubj の句（ある の主語を含む）。
  場所        主な述語に obl で掛かり、助詞が に・へ・から の句（日の句は除く）。から → 元、に・へ → 先。
  日の句      数＋日 を含む句。主な述語に obl で掛かれば 出来事の日（出所 obl）。物の頭に nmod で掛かれば 出来事の日（出所 物への nmod）。
              物の句が何の語かは見ない（「報告」が obj なら、報告に掛かる日も 出来事の日 に成る。日の掛かり先 に残す）。
              ほかの名詞に nmod で掛かれば、その名詞の日（例: 報告の日）として別に残し、出来事の日にはしない。
手で置いた値: 実行の印（た）、否定の印（ぬ・ない、v0.2）、物の取り方（obj、無ければ nsubj）、場所の助詞 3 つ、日の句の掛かり先による分け方。
"""
from __future__ import annotations

import i49_time_slot as TS

VERSION = "入口から表へ v0.2"
NEG = ("ぬ", "ない")
KANJI = dict(一=1, 二=2, 三=3, 四=4, 五=5, 六=6, 七=7, 八=8, 九=9, 十=10)


def _day(tid, by, kids):
    ids = sorted(TS._sub(tid, kids))
    for a, b in zip(ids, ids[1:]):
        if by[a][2] == "NUM" and by[b][1] == "日":
            s = by[a][5]
            return int(s) if s.isdigit() else KANJI.get(s)
    return None


def _phrase(h, by, kids):
    """句の文字。h に直接掛かる case・punct・cop と、nmod の部分木を除く。"""
    cut = set()
    for c in kids.get(h[0], []):
        if c[4] == "nmod":
            cut |= set(TS._sub(c[0], kids))
        elif c[4] in ("case", "punct", "cop"):
            cut.add(c[0])
    return "".join(by[i][5] for i in sorted(TS._sub(h[0], kids)) if i not in cut)


def _case(t, kids):
    return next((c[1] for c in kids.get(t[0], []) if c[4] == "case"), None)


def read(toks, neg=True):
    by = {t[0]: t for t in toks}
    kids = TS._kids(toks)
    root = next((t for t in toks if t[3] == 0), None)
    out = dict(版=VERSION, 主な述語=None, 実行=False, 物=None, 元=None, 先=None, 日=None, 日の出所=None, 日の掛かり先=None, ほかの名詞の日=[], 否定=[])
    if root is None:
        return out
    verb = root if root[2] == "VERB" else next((c for c in kids.get(root[0], []) if c[2] == "VERB" and c[4] == "acl"), None)
    if verb is None:
        for t in toks:
            if t[4] == "nmod" and _day(t[0], by, kids) is not None:
                out["ほかの名詞の日"].append(dict(日=_day(t[0], by, kids), 名詞=_phrase(by[t[3]], by, kids)))
        return out
    out["主な述語"] = verb[1]
    out["実行"] = any(c[4] == "aux" and c[1] == "た" for c in kids.get(verb[0], []))
    out["否定"] = [c[1] for c in kids.get(verb[0], []) if c[4] == "aux" and c[1] in NEG]
    if neg and out["否定"]:
        out["実行"] = False
    ch = kids.get(verb[0], [])
    thing = next((c for c in ch if c[4] == "obj"), None) or next((c for c in ch if c[4] == "nsubj"), None)
    if thing is not None:
        out["物"] = _phrase(thing, by, kids)
    for c in ch:
        if c[4] != "obl":
            continue
        d = _day(c[0], by, kids)
        if d is not None:
            if out["日"] is None:
                out["日"], out["日の出所"], out["日の掛かり先"] = d, "obl", verb[1]
            continue
        k = _case(c, kids)
        if k == "から":
            out["元"] = _phrase(c, by, kids)
        elif k in ("に", "へ"):
            out["先"] = _phrase(c, by, kids)
    for t in toks:
        if t[4] != "nmod" or _day(t[0], by, kids) is None:
            continue
        d = _day(t[0], by, kids)
        if thing is not None and t[3] == thing[0]:
            if out["日"] is None:
                out["日"], out["日の出所"], out["日の掛かり先"] = d, "物への nmod", out["物"]
        else:
            out["ほかの名詞の日"].append(dict(日=d, 名詞=_phrase(by[t[3]], by, kids)))
    return out
