"""辺の窓口 v0.2（試験側の仮の窓口、補助付き診断。掲示板 #596・#598・#599・#603）。通常の入口の成績には数えない。

「対象の物について、照会語の出来事で使った手段は何か」を、辺をたどって答える。辺ごとに、原文の位置と、
自動で取った物か・人が与えた補助か、を残す。足りない辺は 欠落 として返す。
入力の 1 件 = {ID, 行: [{ID, 文}], 照会語, 対象: {行, 位置}, 補助の辺: [{種類, 元: {行, 位置}, 先: {行, 位置}}]}。
  照会語・対象・補助の辺は人が与える（補助）。補助の辺の種類は MADE（出来事 → できた物）と SAME（同じ物）の 2 つ。
辺（測る前に固定）:
  手段 … 自動。述語の行のうち原形が照会語と同じ行（否定は除く）を出来事とし、その行に手段の助詞（MEANS）で付いた名詞。
  できた物 … 条件 A では人が与えた MADE の辺だけを使う。
              条件 B では人の MADE を使わず、出来事の述語が連体（ACL）で修飾している名詞を自動で「できた物」と見なす。
              B が見ているのは「修飾している」という形だけで、その名詞が出来事でできた物かどうかの意味の判断はしていない。
  同じ物 … 人が与えた SAME の辺（両方の条件に同じ物）。向きは無く、つないでたどる。
            v0.2: refer に指示の読み出しの方式の名を渡すと、決定した指し先を 同じ物 の辺（自動）として足す。
            その分の人の辺は入力から外しておく（外したかどうかは入力を作る側の責任で、ここでは調べない）。
たどり方: 対象から 同じ物 でつながる位置の集まりを作り、できた物 がその集まりに入る出来事の 手段 を集める。
  手段の句が 1 種なら 答えあり。それ以外は 未確定 と理由（出来事の行なし／できた物の辺なし／対象までの経路なし／手段なし／手段が複数）。
手で置いた値: 手段の助詞 MEANS、連体のラベル ACL、辺の種類の名。題材の語による分岐は無い。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_refer as RF
import i49zzzzz_shiori_yesno as Y

VERSION = "辺の窓口 v0.2（補助付き診断）"
MEANS = ("で",)
ACL = ("acl",)
MADE, SAME, BY = "できた物", "同じ物", "手段"
AUTO, AID = "自動", "補助"
CONDS = ("A", "B")
HAVE, NONE = "答えあり", "未確定"


def _pos(d):
    return (str(d["行"]), d["位置"])


def events_of(lines, word, parse):
    """本文 → 出来事（原形が照会語の述語の行）ごとに、手段の辺と、連体で修飾している名詞。"""
    out = []
    for ln in lines:
        table = O.word_table(parse(ln["文"]))
        for v in E.predicate_rows(table):
            if v["原形"] != word or any(a["原形"] in Y.NEG for a in v["助動詞"]):
                continue
            means = [dict(種類=BY, 元=dict(行=ln["ID"], 位置=v["位置"]), 先=dict(行=ln["ID"], 位置=n["位置"], 句=Y.phrase(table, n["位置"])),
                          取得=AUTO) for n in v["名詞"] if any(p in MEANS for p in n["助詞"])]
            head = v["係り先"]
            mod = dict(行=ln["ID"], 位置=head["位置"], 句=Y.phrase(table, head["位置"])) if head["ラベル"] in ACL else None
            out.append(dict(行=ln["ID"], 位置=v["位置"], 手段=means, 修飾先=mod))
    return out


def decide(item, parse, cond, refer=None):
    evs = events_of(item["行"], item["照会語"], parse)
    aid = item.get("補助の辺", [])
    group, grew = {_pos(item["対象"])}, True
    same = [dict(e, 取得=AID) for e in aid if e["種類"] == SAME]
    refs = RF.resolve(item["行"], parse, refer) if refer else []
    same += [dict(種類=SAME, 元=dict(行=r["行"], 位置=r["位置"]), 先=r["指し先"], 取得=AUTO, 理由=r["理由"]) for r in refs if r["指し先"]]
    while grew:
        grew = False
        for e in same:
            a, b = _pos(e["元"]), _pos(e["先"])
            if (a in group) != (b in group):
                group |= {a, b}
                grew = True
    edges = list(same)
    made = []
    for ev in evs:
        if cond == "A":
            made += [dict(e, 取得=AID) for e in aid if e["種類"] == MADE and _pos(e["元"]) == (str(ev["行"]), ev["位置"])]
        elif ev["修飾先"]:
            made.append(dict(種類=MADE, 元=dict(行=ev["行"], 位置=ev["位置"]), 先=ev["修飾先"], 取得=AUTO, 意味の判断="していない（修飾の形だけ）"))
    reached = [m for m in made if _pos(m["先"]) in group]
    hit = [b for ev in evs for b in ev["手段"] if any(_pos(m["元"]) == (str(ev["行"]), ev["位置"]) for m in reached)]
    vals = sorted({b["先"]["句"] for b in hit})
    if len(vals) == 1:
        state, why = HAVE, None
    else:
        state = NONE
        why = ("出来事の行なし" if not evs else "できた物の辺なし" if not made else "対象までの経路なし" if not reached
               else "手段なし" if not vals else "手段が複数")
    return dict(条件=cond, 状態=state, 答え=vals[0] if state == HAVE else None, 理由=why,
                たどった辺=reached + hit if state == HAVE else [], 辺=edges + made + [b for ev in evs for b in ev["手段"]],
                出来事=[dict(行=ev["行"], 位置=ev["位置"], 修飾先=ev["修飾先"]) for ev in evs],
                指示の読み出し=refs,
                数=dict(自動=sum(1 for e in made + same if e["取得"] == AUTO) + sum(len(ev["手段"]) for ev in evs),
                       補助=sum(1 for e in made + same if e["取得"] == AID)))


def run(items, parse, refer=None):
    return dict(版=VERSION, 指示=refer, 件={it["ID"]: {c: decide(it, parse, c, refer) for c in CONDS} for it in items})
