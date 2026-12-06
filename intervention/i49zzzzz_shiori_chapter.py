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
