"""試験環境「栞」の章読み段 v0.1（掲示板 #437）: 本文を章の順に入力し、指定の位置で問いを出し、検索した根拠の位置と順位を記録する計測器。

これは計測器で、ことゆいの本体・重み・しきい値は変えない。根拠の検索に使うのは既存の部品だけ:
  問いの波（`i49zzzzz_reread_context.wave` と `near`）と、文字の二つ組の重なりの数（`grams`）。
決まり:
  - 本文の識別子は 作品ID.章.段落、文は段落内の文番号（1 から）。空行と章見出しは段落に数えない。最初の章見出しより前の行（説明）は本文にしない。
  - 章は順に 1 つずつ読む。読んだ章の文だけを索引に入れる（先読みしない、全作品を先に索引化しない）。
  - 問いは、その after_chapter の章を読み終えた所で出す。問いの提示で索引（本文の記憶）は変えない（最初の対照）。
  - 出力は 読了位置・問い ID・既読範囲・検索された根拠の位置と点と順位。選択と生成文はまだ作らないので「未測定」。
    検索結果が有るだけでは、答えられたとも保留できたとも数えない。
  - 保存した状態には、読んだ章の文だけが入る。再開は、本文の指紋と計測器の版が同じ時だけ（違えば止まる。別試行に分ける）。
乱数なし。正解の札は読まない。
"""
from __future__ import annotations

import hashlib
import json
import re

import i49zzzzz_reread_context as C

VERSION = "栞・章読み v0.1"
SKIP = "未測定"
METHODS = ("問いの波", "文字の二つ組")
TOP = 3
HEAD = re.compile(r"^\s*第([一二三四五六七八九十百〇0-9０-９]+)章")
KANJI = {c: i for i, c in enumerate("〇一二三四五六七八九")}


def _num(s):
    s = s.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    if s.isdigit():
        return int(s)
    if s == "十":
        return 10
    if "十" in s:
        a, b = s.split("十")
        return (KANJI[a] if a else 1) * 10 + (KANJI[b] if b else 0)
    if "百" in s:
        raise ValueError(f"章の番号が大きすぎる: {s}")
    return int("".join(str(KANJI[c]) for c in s))


def sentences(par):
    """段落 → 文の並び（「。」「！」「？」の後で切る。閉じ括弧はその文に付ける）。"""
    out, cur = [], ""
    i = 0
    while i < len(par):
        cur += par[i]
        if par[i] in "。！？!?":
            while i + 1 < len(par) and par[i + 1] in "」』）)":
                i += 1
                cur += par[i]
            if cur.strip():
                out.append(cur.strip())
            cur = ""
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out


def parse_work(text, work_id):
    """本文 → [dict(章, 段落=[dict(番号, 文=[...])])]（章の順）。章見出しより前の行は本文にしない。"""
    chapters = []
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            chapters.append(dict(章=_num(m.group(1)), 段落=[]))
            continue
        if not chapters or not line.strip():
            continue
        ch = chapters[-1]
        ch["段落"].append(dict(番号=len(ch["段落"]) + 1, 文=sentences(line.strip())))
    nums = [c["章"] for c in chapters]
    assert nums == sorted(nums) and len(set(nums)) == len(nums), f"章の番号が順に並んでいない: {nums}"
    return chapters


def text_print(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def pos(work_id, ch, par, sent=None):
    p = f"{work_id}.{ch}.{par}"
    return p if sent is None else f"{p}.{sent}"


def new_state(text, work_id):
    return dict(版=VERSION, 作品ID=work_id, 本文の指紋=text_print(text), 読了章=0, 索引=[])


def state_print(state):
    return hashlib.sha256(json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def read_next(state, chapters):
    """次の章を 1 つだけ読み、その文を索引に足す。→ 読んだ章の番号。"""
    done = [c["章"] for c in chapters if c["章"] <= state["読了章"]]
    rest = [c for c in chapters if c["章"] > state["読了章"]]
    assert rest, "もう読む章が無い"
    ch = rest[0]
    assert len(state["索引"]) == sum(len(p["文"]) for c in chapters if c["章"] in done for p in c["段落"]), "索引が既読範囲と合わない"
    for p in ch["段落"]:
        for k, s in enumerate(p["文"], 1):
            state["索引"].append(dict(位置=pos(state["作品ID"], ch["章"], p["番号"], k), 文=s))
    state["読了章"] = ch["章"]
    return ch["章"]


def read_range(state):
    if not state["索引"]:
        return None
    return [state["索引"][0]["位置"], state["索引"][-1]["位置"]]


def search(state, question, top=TOP):
    """問いの文で索引を引く（索引は変えない）。→ {方式: [dict(位置, 点, 順位)]}。点の高い順、同点は本文の順。"""
    out = {}
    q_wave = C.wave(question)
    q_grams = C.grams(question)
    for m in METHODS:
        scored = []
        for i, e in enumerate(state["索引"]):
            if m == METHODS[0]:
                v = round(C.near(q_wave, C.wave(e["文"])), 4)
            else:
                v = len(C.grams(e["文"]) & q_grams)
            scored.append((-v, i, e["位置"], v))
        scored.sort()
        out[m] = [dict(位置=p, 点=v, 順位=r + 1) for r, (_, _, p, v) in enumerate(scored[:top])]
    return out


def ask(state, q, top=TOP):
    """問い 1 つ。→ 出力の行。問いの提示で状態は変えない（変わったら止まる）。"""
    before = state_print(state)
    hits = search(state, q["text"], top)
    assert state_print(state) == before, "問いの提示で本文の記憶が変わった"
    for rows in hits.values():
        for h in rows:
            assert int(h["位置"].split(".")[1]) <= state["読了章"], f"読んでいない章の根拠が出た: {h['位置']}"
    return dict(版=VERSION, 作品ID=state["作品ID"], 読了位置=f"第{state['読了章']}章末", 問いID=q["id"],
                既読範囲=read_range(state), 索引の文の数=len(state["索引"]), 根拠=hits, 選択=SKIP, 生成文=SKIP)


def check_questions(questions, work_id, chapters):
    nums = {c["章"] for c in chapters}
    for q in questions:
        extra = set(q) - {"id", "after_chapter", "text", "work_id"}
        assert not extra, f"問いに許していない欄が有る（札の欄かもしれない）: {sorted(extra)}"
        assert q.get("work_id", work_id) == work_id, f"問いの作品が違う: {q.get('work_id')}"
        assert int(q["after_chapter"]) in nums, f"その章が本文に無い: {q['after_chapter']}"


def run(text, work_id, questions, state=None, stop_after=None, top=TOP):
    """章を順に読み、各章の終わりでその章の問いを出す。state を渡すと続きから。stop_after の章を読み終えて問いを出したら止まる。
    → (出力の行, 状態)。"""
    chapters = parse_work(text, work_id)
    check_questions(questions, work_id, chapters)
    if state is None:
        state = new_state(text, work_id)
    else:
        assert state.get("版") == VERSION and state.get("本文の指紋") == text_print(text) and state.get("作品ID") == work_id, \
            "本文か計測器の版が保存した状態と違う（別試行に分ける）"
    rows = []
    while state["読了章"] < chapters[-1]["章"]:
        ch = read_next(state, chapters)
        for q in questions:
            if int(q["after_chapter"]) == ch:
                rows.append(ask(state, q, top))
        if stop_after is not None and ch >= stop_after:
            break
    return rows, state


# ---- v0.2: 根拠の窓口（掲示板 #446・#447）。読む所は v0.1 と同じ。窓口は検索結果から「既読の文と出典」を返すだけ。 ----
WINDOW_VERSION = "栞・章読み 窓口 v0.3"
# v0.3 = v0.2 と同じ選び方に、生の点の記録（順位・位置・点・同点の数・点の出所・窓に入った理由）を足しただけ（#454）。
SCORE_SOURCE = {"問いの波": "near(wave(問い), wave(文)) を小数 4 桁に丸めた値", "文字の二つ組": "問いと文に共通する文字の二つ組の数"}
MODES = ("A 上位3", "B 順位順に追加", "C 前後から追加", "D 必要な文を渡す")


def ranked(state, question, method):
    """索引の全文を、その方式の点の高い順に（同点は本文の順）。→ [(位置, 点)]。"""
    hits = search(state, question, top=len(state["索引"]))
    return [(h["位置"], h["点"]) for h in hits[method]]


def neighbors(state, first, k, taken):
    """取得位置 first の前後から、既読の範囲で k 文（前を先に、前・後を交互に。段落・章の境は越える。既に窓に有る文は飛ばす）。"""
    order = [e["位置"] for e in state["索引"]]
    i = order.index(first)
    out = []
    d = 1
    while len(out) < k and (i - d >= 0 or i + d < len(order)):
        for j in (i - d, i + d):
            if 0 <= j < len(order) and order[j] not in taken and order[j] not in out and len(out) < k:
                out.append(order[j])
        d += 1
    return out


def window(state, question, method, k, given=None, top=TOP):
    """→ {条件: dict(窓=[位置], 最初の位置, 追加した文の数)}。A は上位 top、B は上位 top+k、C は上位 top に取得 1 位の前後 k 文、
    D は given（試験側が渡した必要な文の位置、無ければ出さない）。索引は変えない。"""
    before = state_print(state)
    rk = ranked(state, question, method)
    base = [p for p, _ in rk[:top]]
    first = rk[0][0] if rk else None
    out = {MODES[0]: dict(窓=base, 最初の位置=first, 追加した文の数=0)}
    b = [p for p, _ in rk[:top + k]]
    out[MODES[1]] = dict(窓=b, 最初の位置=first, 追加した文の数=len(b) - len(base))
    c = base + (neighbors(state, first, k, set(base)) if first else [])
    out[MODES[2]] = dict(窓=c, 最初の位置=first, 追加した文の数=len(c) - len(base))
    if given is not None:
        read = {e["位置"] for e in state["索引"]}
        out[MODES[3]] = dict(窓=[p for p in given if p in read], 最初の位置=None, 追加した文の数=None, 未読で渡せなかった数=sum(p not in read for p in given))
    assert state_print(state) == before, "窓口で本文の記憶が変わった"
    return out


def score_record(state, question, method, conds, top=TOP):
    """生の点の記録（窓の選び方には使わない）。順位表 = 既読の全文を点の高い順（同点は本文の順）に [位置, 点, 順位, 同点の数]。
    窓ごとに、各文の 順位・点・入った理由。C の前後の文には新しい選択点を作らず、理由に距離だけを書く。"""
    rk = ranked(state, question, method)
    count = {}
    for _, v in rk:
        count[v] = count.get(v, 0) + 1
    table = [dict(位置=p, 点=v, 順位=r + 1, 同点の数=count[v]) for r, (p, v) in enumerate(rk)]
    at = {t["位置"]: t for t in table}
    order = [e["位置"] for e in state["索引"]]
    first = rk[0][0] if rk else None
    per = {}
    for c, v in conds.items():
        rows = []
        for j, p in enumerate(v["窓"]):
            if c == MODES[3]:
                why = "渡された"
            elif j < top:
                why = "上位"
            elif c == MODES[1]:
                why = "順位の続き"
            else:
                why = f"1 位の前後（距離 {abs(order.index(p) - order.index(first))}）"
            rows.append(dict(位置=p, 順位=at[p]["順位"], 点=at[p]["点"], 同点の数=at[p]["同点の数"], 入った理由=why))
        per[c] = rows
    return dict(点の出所=SCORE_SOURCE[method], 順位表=table, 窓=per)


def run_window(text, work_id, questions, k, given=None, top=TOP):
    """章を順に読み、各問いの位置で 2 方式 × 窓の条件を出す。given = {問い ID: [必要な文の位置]}（D 条件、試験側だけが渡す）。"""
    chapters = parse_work(text, work_id)
    check_questions(questions, work_id, chapters)
    state = new_state(text, work_id)
    texts = {}
    rows = []
    while state["読了章"] < chapters[-1]["章"]:
        ch = read_next(state, chapters)
        texts = {e["位置"]: e["文"] for e in state["索引"]}
        for q in questions:
            if int(q["after_chapter"]) != ch:
                continue
            g = None if given is None else given.get(q["id"], [])
            w = {m: window(state, q["text"], m, k, g, top) for m in METHODS}
            for m in w.values():
                for cond in m.values():
                    assert all(int(p.split(".")[1]) <= state["読了章"] for p in cond["窓"]), "読んでいない章の文が窓に入った"
            rows.append(dict(版=WINDOW_VERSION, 作品ID=work_id, 読了位置=f"第{state['読了章']}章末", 問いID=q["id"], 追加の数=k,
                             窓=w, 出典={p: texts[p] for m in w.values() for cond in m.values() for p in cond["窓"]},
                             点の記録={m: score_record(state, q["text"], m, w[m], top) for m in METHODS},
                             D条件=given is not None, 回答=SKIP))
    return rows


def score_window(rows, need):
    """need = {問い ID: [必要な文の位置]}（札、採点だけが読む）。→ {方式: {条件: dict(問い数, 必要な文, 回収, 全部回収した問い, 追加で読んだ文)}}。
    必要な文が空の問い（読んだ範囲では答えが出ない例）は「必要なし」で別に数え、0/0 を成功とは数えない。回答と保留判断は未測定。
    問い別 = 問い・方式・条件ごとの 何文／何文 と、全部そろったか（#448）。"""
    out = {}
    per = []
    for r in rows:
        want = set(need.get(r["問いID"], []))
        for m, conds in r["窓"].items():
            for c, v in conds.items():
                got_q = want & set(v["窓"])
                per.append(dict(問いID=r["問いID"], 方式=m, 条件=c, 必要な文=len(want), 回収=len(got_q),
                                全部そろった=(len(want) > 0 and got_q == want), 追加した文の数=v["追加した文の数"],
                                既読に根拠なし=(len(want) == 0)))
                t = out.setdefault(m, {}).setdefault(c, dict(問い数=0, 必要なしの問い=0, 必要な文=0, 回収=0, 全部回収した問い=0, 追加で読んだ文=0))
                t["問い数"] += 1
                t["追加で読んだ文"] += v["追加した文の数"] or 0
                if not want:
                    t["必要なしの問い"] += 1
                    continue
                got = want & set(v["窓"])
                t["必要な文"] += len(want)
                t["回収"] += len(got)
                t["全部回収した問い"] += int(got == want)
    return dict(版=WINDOW_VERSION, 回答="未測定", 保留判断="未測定", 方式=out, 問い別=per)
