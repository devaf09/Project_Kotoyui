"""時の欄 v0.1（研究担当 #1044・#1046、測る側の claude）。文の時の言い方を、出来事の日に上書きせず別の欄に残す。

初回は「形の観測と基準の候補まで」。日は確定しない（確定した日の欄はいつも「未解決」）。核へは渡さない。
語の一覧は使わない。解析の口（GiNZA）の語の並び（見出し語・品詞・掛かる先・掛かり方・表の形）の形だけを見る:
  句     述語（動詞）か、です の付く名詞の根に掛かる語を頭に、その下の語を全部まとめた物（頭に付く格の助詞は句に入れず、助詞として残す）。
  形の合図（時の候補に成る印。手で置いた）:
    数       句の中に数（NUM）が在る
    指す語付き 頭に det の語が付く（その 翌日）
    助詞なし 述語に obl で掛かり、格の助詞が付かない
    副詞     述語に advmod で掛かる（普通の副詞も入る。時と断定しない）
  時の候補   形の合図が 1 つでも在る句
  場所の候補 述語に obl で掛かり、格の助詞が に・へ・から・で の句（手で置いた 4 つの助詞）
  指す語     品詞が代名詞（PRON）の句（そこ）。基準を指す語と場所の両方の候補に残す
  両方に入る句は両方の候補を残す（時か場所かは決めない）。どちらにも入らない句は欄に載せない（物を表す obj など）。
基準の候補（時の候補ごと。どれが要るかは決めない）:
  先の出来事  これより前の行の述語（行と原形）を全部。最近の行だけに固定しない
  報告の日    この行と前の行の、です の付く名詞の根に nmod で掛かり、数を含む句
  発話の日    いつも候補に入れる（値は持たない）
別の欄:
  報告の日   上の「報告の日」の句（出来事の日の欄に上書きしない）
  予定か実行か 根の見出し語・品詞と、根に付く aux・cop の表の形をそのまま（判定しない）
  指示の語   既存の入口の指示の候補は使っていない（未使用と書く）
手で置いた値: 形の合図 4 つ、場所の候補の助詞 4 つ、述語の印（VERB か、cop の付く名詞の根）。
"""
from __future__ import annotations

VERSION = "時の欄 v0.1"
PLACE_CASES = ("に", "へ", "から", "で")
SLOT_RELS = ("obl", "advmod", "nmod")


def _kids(toks):
    k = {}
    for t in toks:
        k.setdefault(t[3], []).append(t)
    return k


def _sub(tid, kids):
    out = [tid]
    for c in kids.get(tid, []):
        out += _sub(c[0], kids)
    return out


def _is_pred(t, kids):
    if t[2] == "VERB":
        return True
    return t[3] == 0 and any(c[4] == "cop" for c in kids.get(t[0], []))


def read_line(no, toks, before=()):
    """1 行（1 文か数文）の語の並び → 時の欄。before = 前の行の read_line の結果の並び。"""
    by, kids = {t[0]: t for t in toks}, _kids(toks)
    report = []
    for t in toks:
        if t[3] == 0 and t[2] != "VERB" and any(c[4] == "cop" for c in kids.get(t[0], [])):
            for c in kids.get(t[0], []):
                if c[4] == "nmod" and any(by[i][2] == "NUM" for i in _sub(c[0], kids)):
                    report.append(dict(行=no, 句="".join(by[i][5] for i in sorted(_sub(c[0], kids)) if not (by[i][3] == c[0] and by[i][4] == "case")), 掛かる先=t[1]))
    reports = report + [r for b in before for r in b["報告の日"]]
    events = [dict(行=b["行"], 述語=p) for b in before for p in b["述語"]]
    slots = []
    for h in toks:
        head = by.get(h[3])
        if h[4] not in SLOT_RELS or head is None or not _is_pred(head, kids) or h[2] == "PUNCT":
            continue
        if h[4] == "nmod" and head[2] == "VERB":
            continue
        ids = sorted(_sub(h[0], kids))
        cases = [by[i][5] for i in ids if by[i][3] == h[0] and by[i][4] == "case"]
        text = "".join(by[i][5] for i in ids if not (by[i][3] == h[0] and by[i][4] in ("case", "punct")))
        sig = []
        if any(by[i][2] == "NUM" for i in ids):
            sig.append("数")
        if any(c[4] == "det" for c in kids.get(h[0], [])):
            sig.append("指す語付き")
        if h[4] == "obl" and not cases:
            sig.append("助詞なし")
        if h[4] == "advmod":
            sig.append("副詞")
        cand = []
        if h[2] == "PRON":
            cand = ["指す語", "場所"]
        else:
            if sig:
                cand.append("時")
            if h[4] == "obl" and any(c in PLACE_CASES for c in cases):
                cand.append("場所")
        if h[4] == "nmod":
            continue                                   # 報告の日は別の欄
        if not cand:
            continue
        s = dict(行=no, 句=text, 頭=h[1], 品詞=h[2], 掛かり方=h[4], 助詞=cases, 掛かる先=head[1], 形の合図=sig, 候補=cand, 確定した日="未解決")
        if "時" in cand:
            s["基準の候補"] = dict(先の出来事=events, 報告の日=reports, 発話の日=True)
        slots.append(s)
    roots = [t for t in toks if t[3] == 0]
    plan = [dict(根=r[1], 品詞=r[2], 付く語=[c[5] for c in kids.get(r[0], []) if c[4] in ("aux", "cop")]) for r in roots]
    preds = [t[1] for t in toks if t[2] == "VERB" and t[4] in ("ROOT", "acl", "advcl", "conj")]
    return dict(版=VERSION, 行=no, 欄=slots, 報告の日=report, 予定か実行か=plan, 述語=preds, 指示の語="未使用")
