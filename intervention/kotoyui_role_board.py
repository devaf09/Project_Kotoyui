"""語の役の板 v0.1（完成の道。docs/completion_track.md の 3 節）。

ねらい: 「この名詞は場所か、時か、人か、物か」「この助詞と述語の組は場所を取るか」を、手で書いた語の一覧ではなく、数えから決める。
考え方（疑問の語との共鳴）: 疑問の語（どこ・いつ・誰・何）は、役を問う語である。「どこ」が入る席（助詞と述語の組）は、場所が入る席。
  同じ席によく入る名詞は、その疑問の語と同じ役を持つ、と読む。席 = 語に付いた助詞と、掛かる先の語の組。
  種 = 役ごとの疑問の語と、その指示の語（こそあどの並び。SEEDS）。種が入った席を数え、席ごとに役の割合を出す。
  名詞は、自分が入った席の役の割合を、回数で重ねて（対数で足して）役を決める。
使う物: 解析の口の語の並び（番号・見出し語・品詞・掛かる先・掛かり方・表の形）だけ。細かい品詞や固有表現の札は使わない。
作り方: tools/kotoyui_role_board_build.py が、会話文の集まりを解析に掛けて数え、板（JSON）を書く。板は読むだけ。
読み方:
  board = load(path)
  seat_role(board, 席)   → その席に入る語の役の割合（種の数えから。数えが無ければ None）
  noun_role(board, 名詞) → その名詞の役の割合（席の重ねから。数えが足りなければ None）
手で置いた値: 種の語（SEEDS）、足し込みの 1（SMOOTH）、名詞を読むのに要る最小の回数（MIN_NOUN）、席を読むのに要る最小の回数（MIN_SEAT）。
  役は 4 つ（場所・時・人・物）。しきい値で役を決める所は無い（割合をそのまま返す。使う側が比べる）。
乱数なし。
"""
from __future__ import annotations

import gzip
import json
import math

VERSION = "語の役の板 v0.1"
ROLES = ("場所", "時", "人", "物")
SEEDS = {
    "場所": ("どこ", "ここ", "そこ", "あそこ"),
    "時": ("いつ",),
    "人": ("誰", "だれ", "どなた"),
    "物": ("何", "これ", "それ", "あれ", "どれ"),
}
SEED_ROLE = {w: r for r, ws in SEEDS.items() for w in ws}
NOUNS = ("NOUN", "PROPN", "PRON")
PRED = ("VERB", "ADJ", "AUX")
TOPIC = ("は", "も")          # 席の助詞から外す係りの助詞（ほかの助詞が在る時だけ）
BARE, COP, OF = "φ", "だ", "の"
SMOOTH = 1.0
MIN_NOUN, MIN_SEAT = 5, 3


def case_of(toks, i):
    """語 i（1 始まり）に case で掛かる語の表の形を、並びの順に。→ [助詞]。cop で掛かる「なら」も助詞として読む。"""
    out = []
    for t in toks:
        if t[3] == i and t[0] != i:
            if t[4] == "case":
                out.append(t[5])
            elif t[4] == "cop" and t[5] == "なら":
                out.append("なら")
    return out


def seat_case(cases):
    """席に使う助詞: 係りの助詞（は・も）は、ほかの助詞が在れば外す。無ければ φ。"""
    core = [c for c in cases if c not in TOPIC] or list(cases)
    return "+".join(core) if core else BARE


def seats(toks):
    """語の並び → [(番号, 見出し語, 品詞, 席)]。名詞（NOUN・PROPN・PRON）ごとに 1 つ。複合の前の語（compound）は除く。
    席 = (助詞, 掛かる先の見出し語)。掛かる先が述語なら その見出し語、名詞に「の」で掛かるなら (の, その名詞)、
    自分が述語（だ が付く、または文の根で掛かる先が無い）なら (だ, "")。"""
    by = {t[0]: t for t in toks}
    out = []
    for t in toks:
        if t[2] not in NOUNS or t[4] == "compound":
            continue
        cases = case_of(toks, t[0])
        has_cop = any(k[3] == t[0] and k[4] == "cop" and k[5] != "なら" for k in toks)
        head = by.get(t[3]) if t[3] and t[3] != t[0] else None
        if has_cop or head is None:
            seat = (COP, "")
        elif head[2] in PRED:
            seat = (seat_case(cases), head[1])
        elif OF in cases:
            seat = (OF, head[1])
        else:
            seat = (seat_case(cases), head[1])
        out.append((t[0], t[1], t[2], seat))
    return out


def seat_key(seat):
    return seat[0] + "\t" + seat[1]


def build(counts):
    """counts = {名詞の見出し語: {席の鍵: 回数}}。→ 板。
    席の表 = 種の語が入った回数（役ごと）。名詞の表 = 席の重ねで出した役の対数の点（種の語そのものは名詞の表に入れない）。"""
    seat_tab = {}
    for w, role in SEED_ROLE.items():
        for k, n in counts.get(w, {}).items():
            seat_tab.setdefault(k, [0] * len(ROLES))[ROLES.index(role)] += n
    total = [sum(v[i] for v in seat_tab.values()) for i in range(len(ROLES))]
    nseat = max(1, len(seat_tab))

    def logp(k, i):
        return math.log((seat_tab.get(k, [0] * len(ROLES))[i] + SMOOTH) / (total[i] + SMOOTH * nseat))

    nouns = {}
    for w, tab in counts.items():
        if w in SEED_ROLE:
            continue
        seen = {k: n for k, n in tab.items() if k in seat_tab}
        n_all, n_seen = sum(tab.values()), sum(seen.values())
        if n_seen < MIN_NOUN:
            continue
        score = [sum(n * logp(k, i) for k, n in seen.items()) / n_seen for i in range(len(ROLES))]
        nouns[w] = dict(回数=n_all, 種の席での回数=n_seen, 点=[round(x, 4) for x in score])
    return dict(版=VERSION, 役=list(ROLES), 種=SEEDS, 種の回数=total, 席=seat_tab, 名詞=nouns)


def save(board, path):
    data = json.dumps(board, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with (gzip.open(path, "wb") if path.endswith(".gz") else open(path, "wb")) as f:
        f.write(data)


def load(path):
    with (gzip.open(path, "rb") if path.endswith(".gz") else open(path, "rb")) as f:
        return json.loads(f.read().decode("utf-8"))


def seat_role(board, seat):
    """席 → 役の割合。役ごとに「種の語がその席に入った回数 ÷ その役の種の全部の回数」を出し、4 つの役で割合に直す
    （種の語の多い少ないに引かれない形）。その席の回数が MIN_SEAT に足りなければ None。"""
    row = board["席"].get(seat_key(seat))
    if not row or sum(row) < MIN_SEAT:
        return None
    tot = board["種の回数"]
    like = [(row[i] + 0.0) / max(1, tot[i]) for i in range(len(board["役"]))]
    s = sum(like)
    return {r: like[i] / s for i, r in enumerate(board["役"])}


def noun_role(board, lemma):
    """名詞 → 役の割合（席の重ねの点を、割合に直した物）。種の語は、その役を 1 として返す。板に無ければ None。"""
    if lemma in SEED_ROLE:
        return {r: 1.0 if r == SEED_ROLE[lemma] else 0.0 for r in board["役"]}
    row = board["名詞"].get(lemma)
    if not row:
        return None
    m = max(row["点"])
    e = [math.exp(x - m) for x in row["点"]]
    s = sum(e)
    return {r: e[i] / s for i, r in enumerate(board["役"])}
