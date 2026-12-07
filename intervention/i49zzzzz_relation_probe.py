"""関係の窓口（試験側の仮の窓口、補助付き診断。掲示板 #559・#589・#592・#593）。通常の入口の成績には数えない。

人が与えた出典付きの関係を同じ形で受け、読み出しの方式だけを替えて、答えと根拠を返す。本文は読まない。
入力の 1 件 = {ID, 個体: [{個体, 語}], 関係: [{種類, 元, 先, 行}], 問い: {対象, 時点}}。
  種類は KIND_ROLE（器 → 担い手。同じ器に後の行で又来たら、その行から後はそれが有効）と KIND_IN（器 → 中身の個体）の 2 つだけ。
  時点 = 行の番号（その行までを有効とする）。「今」は最後の行の番号を人が入れる。関係・個体・時点はどれも人が与えた補助。
方式（測る前に固定。どの方式にも同じ関係を、行の順に 1 つずつ見せる。どの方式も履歴を捨てない）:
  固定 … 中身の関係を読んだ時、その器のその時の担い手を個体に付ける。後で器の担い手が替わっても付け直さない。
  付直 … 固定と同じに付け、器の担い手が替わった行で、その器の中身の個体に新しい値を付け足す（古い印は行と共に残す）。
  語   … 付直と同じだが、印を個体ではなく語に付ける（同じ語の別の個体へ漏れるかを見る対照）。
  板   … 何も付けない。関係をそのまま持ち、問われた時に 個体 →（中身の逆）→ 器 →（担い手）とたどる。
  読み出し: 印の方式は、対象（語の方式では対象の語）の印のうち、付けた行が時点以下で最も後の物。
            板は、行が時点以下の関係だけで、器ごとに最も後の担い手を使う。
  答えの値が 1 種なら 答えあり、無ければ 未確定、2 種以上なら 割れ。根拠 = 使った関係の行。
手で置いた値: 関係の種類 2 つ、たどる順（中身の逆 → 担い手）、方式の名。題材の語による分岐は無い。
"""
from __future__ import annotations

VERSION = "関係の窓口 v0.1（補助付き診断）"
KIND_ROLE = "担当"
KIND_IN = "中身"
MODES = ("固定", "付直", "語", "板")
HAVE, NONE, SPLIT = "答えあり", "未確定", "割れ"


def _tags(item, mode):
    """印の方式: 関係を行の順に見て、付けた印の一覧 [{鍵, 値, 付けた行, 根拠の行}] を返す。"""
    word = {x["個体"]: x["語"] for x in item["個体"]}
    key = (lambda ind: word[ind]) if mode == "語" else (lambda ind: ind)
    role, inside, tags = {}, {}, []
    for r in sorted(item["関係"], key=lambda r: r["行"]):
        if r["種類"] == KIND_IN:
            inside.setdefault(r["元"], []).append((r["先"], r["行"]))
            if r["元"] in role:
                tags.append(dict(鍵=key(r["先"]), 値=role[r["元"]][0], 付けた行=r["行"], 根拠の行=[role[r["元"]][1], r["行"]]))
        elif r["種類"] == KIND_ROLE:
            first = r["元"] not in role
            role[r["元"]] = (r["先"], r["行"])
            if mode != "固定" or first:
                tags += [dict(鍵=key(ind), 値=r["先"], 付けた行=r["行"], 根拠の行=[r["行"], ln]) for ind, ln in inside.get(r["元"], [])]
    return tags


def _board(item, target, at):
    """板: 時点までの関係だけで、対象を中身に持つ器 → その器の最も後の担い手。"""
    rel = [r for r in item["関係"] if r["行"] <= at]
    out = []
    for c in (r for r in rel if r["種類"] == KIND_IN and r["先"] == target):
        roles = sorted((r for r in rel if r["種類"] == KIND_ROLE and r["元"] == c["元"]), key=lambda r: r["行"])
        if roles:
            out.append(dict(値=roles[-1]["先"], 根拠の行=[roles[-1]["行"], c["行"]]))
    return out


def decide(item, mode):
    q = item["問い"]
    if mode == "板":
        hits = _board(item, q["対象"], q["時点"])
        log = []
    else:
        word = {x["個体"]: x["語"] for x in item["個体"]}
        k = word[q["対象"]] if mode == "語" else q["対象"]
        log = _tags(item, mode)
        mine = [t for t in log if t["鍵"] == k and t["付けた行"] <= q["時点"]]
        last = max((t["付けた行"] for t in mine), default=None)
        hits = [dict(値=t["値"], 根拠の行=t["根拠の行"]) for t in mine if t["付けた行"] == last]
    vals = sorted({h["値"] for h in hits})
    state = HAVE if len(vals) == 1 else SPLIT if vals else NONE
    return dict(方式=mode, 状態=state, 答え=vals[0] if state == HAVE else None, 根拠=hits, 印の記録=log)


def run(items):
    out = {it["ID"]: {m: decide(it, m) for m in MODES} for it in items}
    return dict(版=VERSION, 件=out, 与えた関係の数={it["ID"]: len(it["関係"]) for it in items})
