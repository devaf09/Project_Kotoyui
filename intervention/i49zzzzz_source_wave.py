"""出どころの読み v0.1 と、出どころで数える思考の波（掲示板 #631 の順番 2、試験部品。通常の入口には繋がない）。

ねらい: 同じ報告を何人が言ったかではなく、誰が確かめた事かで支持を数える。引用・伝言を独立な一票にしない。
  出どころが読めない時は、候補と「不明」の理由を残して、数えない。
使う既存の物: 行頭の話者（思考の波の経路 v0.1）、述語の行・否定・疑問の欄（物の場所の読み出し）、語の表（観測器）、器と解き直し（思考の波の経路 v0.1）。
決まり（測る前に固定。開発対照の 6 条件の解析を見ながら置いた。未見の材料では確かめていない）:
  説明の行: 話者 S の行で、(名詞, 場所) の組が 1 つも無い行。S の次の報告が「すぐ次の行」の時だけ、その報告の説明として使う。
  人: 行頭の話者として既に出た名・解析が固有名とした名詞・説明の行で主語に成った名詞。S 自身は除く。
  述語ごとに読む。否定の述語・疑問の述語・補助の語（係り方が FIXED）は数えない。
    述語に付いた人（直接か、付いた名詞に「の」で掛かる人）= その述語の出どころ。人が付かない述語 = S 自身。
    主語の人 X と、主語でない人 Y が同じ述語に付く時は「X は Y から」の鎖とし、その述語の出どころは Y。
  出どころ = 数えた述語の出どころの集まり。鎖の有る人は、鎖の先の人に置き換える（繰り返す）。
  数えた述語が 1 つも無ければ 不明（理由を残す）。
  数え方（mode="出どころ"）: 報告の (名詞, 場所) を、出どころの人ごとに 1 回だけ器に聞かせる。同じ (出どころ, 名詞, 場所) は 2 度目から数えない。
    説明の無い報告の出どころは話者。不明の報告は聞かせず、場所を候補に残し、不明の出典に記録する。
  対照（mode="話者"）: 説明を使わず、話者ごとに 1 回（思考の波の経路 v0.1 と同じ数え方）。
  読む: 支持は丸めない。差と比も丸めない値から出す（比の分母が 0 以下なら None = 未定義。248 節の想定外 3 の後、取り下げで分母が負のほぼ 0 に成る場合も未定義にした）。判定の幅は既存の MARGIN のまま（新しい閾値なし）。
更新（new の update=True の時だけ。入口 v0.5 が使う。既定は False で、v0.1 の出力は変わらない）:
  同じ出どころの人が、同じ物について前と違う場所を報告した時は、その人の前の場所への票を取り下げて、新しい場所に 1 票入れる（人は 1 つの物に 1 票）。
  取り下げ = 前の (物, 場所) の鍵を逆向きに 1 回聞かせる。同じ行の中に場所が 2 つ有る時は、互いに取り下げない。出典は消さず「取り下げ」の印を付ける。場所は候補に残る。話者の無い行は、1 人の語り手として扱う。
否定を除く（new の skip_neg=True の時だけ。入口 v0.5 が使う）: 否定の述語・疑問の述語の場所の行は、票にしない（説明の行にもしない）。
慎重（new の careful=True の時だけ。入口 v0.7 が使う。更新あり・否定を除く が前提）:
  伝聞・引用で、話者と違う人に帰る票について: その人の同じ報告が取り下げ済みなら数えない。その人が同じ物に別の場所の票を持つなら数えず、「食い違う伝聞」に記録する（伝聞で本人の票を上書きしない）。
  本人が、前に自分で言った (物, 場所) を否定した行は、その票を取り下げる。本人が改めて言えば数え直す。
  後からの説明（explain_later）: 聞き返しの返事として受けた、組の無い行。その話者のいちばん新しい報告の票を、読めた出どころに付け直す。
未対応: 名の無い伝聞（「人から聞いた」）、物が主語の説明、報告の後に来る説明、離れた行の説明、説明が別の報告に掛かる場合、同じ人の言い換えた名。
修飾を残す（new の mark=True の時だけ。掲示板 #723 の開発用の比較）: 物を、名に掛かる述語の印つきの鍵で持つ（決まりは物の場所の読み出しの側）。
手で置いた値: 説明は「すぐ次の行」だけ、人の決め方 3 つ、主語のラベル SUBJ、補助の係り方 FIXED、「の」。ほかは既存の部品の値のまま。
乱数なし。
"""
from __future__ import annotations

import copy

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_where as W
import i49zzzzz_think_wave as T
import i49zzzzz_trace as TR

VERSION = "出どころの読み v0.1"
MODES = ("話者", "出どころ")
SUBJ, FIXED, PROPER = "nsubj", "fixed", "PROPN"
KNOWN, UNKNOWN = "出どころあり", "不明"
SELF = "自分"


def explain(text, me, speakers, parse):
    """説明の行 → 状態・出どころ（S 自身は me の名で入る）・鎖・述語ごとの記録。"""
    table = O.word_table(parse(text))
    by = {r["位置"]: r for r in table}
    base = {v["位置"]: v for v in E.predicate_rows(table)}
    people = set(speakers) | {r["原形"] for r in table if r["UPOS"] == PROPER}
    people |= {r["原形"] for r in table if r["依存ラベル"] == SUBJ and r["UPOS"] in W.NOUNS}
    people.discard(me)
    preds, chains, srcs = [], [], []
    for r in W.rows_of(text, parse):
        rec = dict(位置=r["位置"], 原形=r["原形"])
        why = "否定" if r["否定"] else "疑問" if r["疑問"] else "補助の語" if base[r["位置"]]["係り先"]["ラベル"] == FIXED else None
        if why:
            preds.append(dict(rec, 数えない理由=why))
            continue
        subj, other = [], []
        for n in r["名詞"]:
            if n["共有"]:
                continue
            w = by[n["位置"]]
            if w["原形"] == me:
                continue
            if w["原形"] in people:
                (subj if w["依存ラベル"] == SUBJ else other).append(w["原形"])
                continue
            other += [m["原形"] for m in table if m["係り先の位置"] == n["位置"] and m["依存ラベル"] == "nmod"
                      and m["原形"] in people and any(p in W.OF for p in m["付いた助詞"])]
        if subj and other:
            chains += [[x, y] for x in subj for y in other]
            mine = other
        else:
            mine = subj or other or [me]
        preds.append(dict(rec, 主語の人=subj, ほかの人=other, 出どころ=[SELF if x == me else x for x in mine]))
        srcs += [x for x in mine if x not in srcs]
    for _ in range(len(chains) + 1):
        nxt = []
        for x in srcs:
            for y in ([c[1] for c in chains if c[0] == x] or [x]):
                if y not in nxt:
                    nxt.append(y)
        if nxt == srcs:
            break
        srcs = nxt
    return dict(版=VERSION, 状態=KNOWN if srcs else UNKNOWN, 出どころ=srcs, 鎖=chains, 述語=preds,
                理由=None if srcs else "数えられる述語なし")


def new(mode, dims=T.RC.DIMS, update=False, skip_neg=False, careful=False, mark=False):
    assert mode in MODES and (not careful or (update and skip_neg))
    st = dict(T.new(dims), 数え方=mode, 話者=[], 説明={}, 直前=None, 不明={}, 更新=bool(update), 票={}, 否定を除く=bool(skip_neg))
    if careful:
        st.update(慎重=True, 取り下げ済み=set(), 食い違う伝聞=[], 報告={}, 後からの説明=[])
    if mark:                                                     # 修飾を残す（物の場所の読み出しの mark。既定では欄も作らない）
        st["修飾"] = True
    return st


def _withdraw(st, s, noun, place, line_id, steps, why):
    """s の (noun, place) への票を取り下げる: 前の鍵を逆向きに 1 回聞かせ、出典に印を付ける（消さない）。"""
    st["聞いた"].discard((s, noun, place))
    for e in st["鍵"][(noun, place)]:
        if e["出どころ"] == s and not e.get("取り下げ"):
            e["取り下げ"] = line_id
    st["器"].hear(-T.key_of(noun, place, dims=st["器"].D))
    steps.append(dict(組=[noun, place], 出どころ=s, した事=why))
    if st.get("慎重"):
        st["取り下げ済み"].add((s, noun, place))


def _cast(st, who, s, pair, line_id, ex_id, steps):
    """出どころ s の 1 票を入れる。→ 聞かせた回数（0 か 1）。"""
    if (s,) + pair in st["聞いた"]:
        steps.append(dict(組=list(pair), 出どころ=s, した事="数えない（同じ出どころ）"))
        return 0
    if st.get("慎重") and who is not None and s != who:                      # 伝聞・引用で、ほかの人に帰る票
        if (s,) + pair in st["取り下げ済み"]:
            steps.append(dict(組=list(pair), 出どころ=s, した事="数えない（取り下げ済みの報告の引用）"))
            return 0
        own = st["票"].get((s, pair[0]))
        if own is not None and own["場所"] and pair[1] not in own["場所"]:
            st["食い違う伝聞"].append(dict(ID=line_id, 話者=who, 出どころ=s, 組=list(pair), 本人の場所=list(own["場所"])))
            steps.append(dict(組=list(pair), 出どころ=s, した事="数えない（本人の報告と食い違う伝聞）"))
            return 0
    if st.get("慎重"):
        st["取り下げ済み"].discard((s,) + pair)                               # 本人が改めて言えば、数え直す
    vote = st["票"].get((s, pair[0])) if st["更新"] else None
    if vote is not None and vote["ID"] != line_id:                           # 前の行の票。同じ行の中の別の場所は取り下げない
        for place in [x for x in vote["場所"] if x != pair[1]]:
            _withdraw(st, s, pair[0], place, line_id, steps, "取り下げた（同じ出どころの新しい報告）")
        vote = None
    if st["更新"]:
        st["票"][(s, pair[0])] = dict(ID=line_id, 場所=(vote["場所"] if vote else []) + [pair[1]])
    st["聞いた"].add((s,) + pair)
    st["鍵"].setdefault(pair, []).append(dict(ID=line_id, 話者=who, 出どころ=s, 説明の行=ex_id))
    st["器"].hear(T.key_of(*pair, dims=st["器"].D))
    steps.append(dict(組=list(pair), 出どころ=s, した事="聞かせた"))
    return 1


def receive(state, line, parse):
    """line = {ID, 文}。→ 新しい状態（元は変えない）。"""
    st = copy.deepcopy(state)
    who = T.speaker_of(line["文"])
    gap = TR.seen_line(line, who, parse, st["否定を除く"])               # 覗き口（見るだけ）
    before = len(st["保存"]["行"])
    st["保存"] = W.keep([line], parse, state=st["保存"], mark=st.get("修飾", False))
    pairs, skipped, steps = [], False, []
    for row in st["保存"]["行"][before:]:
        if st["否定を除く"] and (row["否定"] or row["疑問"]):
            skipped = True
            if st.get("慎重") and row["否定"] and not row["疑問"]:           # 本人が、前に自分で言った場所を否定した時は、その票を取り下げる
                for n in row["ほかの名詞"]:
                    own = st["票"].get((who, n["句"]))
                    for p in row["場所"]:
                        if n["句"] != who and own is not None and p["表示"] in own["場所"]:
                            _withdraw(st, who, n["句"], p["表示"], line["ID"], steps, "取り下げた（本人の否定）")
                            own["場所"] = [x for x in own["場所"] if x != p["表示"]]
            continue
        for n in row["ほかの名詞"]:
            if n["句"] != who:
                pairs += [(n["句"], p["表示"]) for p in row["場所"]]
    if not pairs and skipped:
        if not steps:
            st["器"].tick()
            steps.append(dict(組=None, した事="時間だけ進めた（否定・疑問の行）"))
    elif not pairs:
        st["器"].tick()
        steps.append(dict(組=None, した事="時間だけ進めた"))
        if who is not None:
            st["説明"][who] = dict(ID=line["ID"], 読み=explain(line["文"], who, st["話者"], parse))
    else:
        ex = st["説明"].get(who) if st["数え方"] == "出どころ" else None
        if ex is not None and ex["ID"] != st["直前"]:
            ex = None
        srcs = [who] if ex is None else ex["読み"]["出どころ"]
        for pair in pairs:
            heard = sum(_cast(st, who, s, pair, line["ID"], ex["ID"] if ex else None, steps) for s in srcs)
            if not srcs:
                st["不明"].setdefault("\t".join(pair), []).append(dict(ID=line["ID"], 話者=who, 説明の行=ex["ID"], 理由=ex["読み"]["理由"]))
                steps.append(dict(組=list(pair), 出どころ=None, した事="数えない（出どころ不明）"))
            if not heard:
                st["器"].tick()
        if st.get("慎重"):
            st["報告"][who] = dict(ID=line["ID"], 組=[list(p) for p in pairs], 出どころ=list(srcs))
    if who is not None and who not in st["話者"]:
        st["話者"].append(who)
    st["直前"] = line["ID"]
    st["記録"].append(dict(ID=line["ID"], 話者=who, 刻み=steps))
    TR.kept_line(line, steps, gap)
    return st


def explain_later(state, line, parse):
    """聞き返しの返事として受けた行（careful の状態だけ）。組の有る行は普通の報告として受ける。
    組の無い行は、その話者のいちばん新しい報告への、後からの説明として読み、票を付け直す:
      読みが 不明 なら何もしない。出どころあり なら、その報告で数えていた出どころのうち読みに無い人の票（その報告の行から入った物だけ）を取り下げ、
      読みに有って数えていなかった人の票を入れる。次の行の報告の説明には使わない。"""
    assert state.get("慎重")
    who = T.speaker_of(line["文"])
    probe = W.keep([line], parse, mark=state.get("修飾", False))["行"]
    if any(n["句"] != who and not (r["否定"] or r["疑問"]) for r in probe for n in r["ほかの名詞"]) or any(r["否定"] for r in probe):
        return receive(state, line, parse)
    st = copy.deepcopy(state)
    gap = TR.seen_line(line, who, parse, st["否定を除く"])               # 覗き口（見るだけ）
    st["保存"] = W.keep([line], parse, state=st["保存"], mark=st.get("修飾", False))
    steps = []
    rep = st["報告"].get(who)
    ex = explain(line["文"], who, st["話者"], parse) if who is not None else None
    note = dict(ID=line["ID"], 話者=who, 報告の行=rep["ID"] if rep else None, 読み=ex, 前の出どころ=list(rep["出どころ"]) if rep else None)
    if rep is None or ex is None:
        note["した事"] = "結べる報告なし"
    elif ex["状態"] == UNKNOWN:
        note["した事"] = "出どころ不明のまま"
    else:
        new_srcs = ex["出どころ"]
        for noun, place in rep["組"]:
            for s in [x for x in rep["出どころ"] if x not in new_srcs]:
                if any(e["ID"] == rep["ID"] and e["出どころ"] == s and not e.get("取り下げ") for e in st["鍵"].get((noun, place), [])):
                    _withdraw(st, s, noun, place, line["ID"], steps, "取り下げた（後からの説明で出どころが変わった）")
            for s in [x for x in new_srcs if x not in rep["出どころ"]]:
                _cast(st, who, s, (noun, place), rep["ID"], line["ID"], steps)
            for u in st["不明"].get(noun + "\t" + place, []):
                if u["ID"] == rep["ID"] and not u.get("解決"):
                    u["解決"] = line["ID"]
        rep["出どころ"] = list(new_srcs)
        note["した事"] = "付け直した"
    if not any(x["した事"] == "聞かせた" or x["した事"].startswith("取り下げた") for x in steps):
        st["器"].tick()
        steps.append(dict(組=None, した事="時間だけ進めた（後からの説明）"))
    st["後からの説明"].append(note)
    if who is not None and who not in st["話者"]:
        st["話者"].append(who)
    st["直前"] = line["ID"]
    st["記録"].append(dict(ID=line["ID"], 話者=who, 刻み=steps))
    TR.kept_line(line, steps, gap)
    return st


def _linked(state, base, links):
    """経路（後の言及 → 前の言及。どちらも (行, 位置)）を、保存の鍵の対に直す。問いの物に片方が入っている対だけ使う。
    → (足す鍵, 使った対, 置き換える組)。置き換える組 = 前の鍵の組のうち、生きている票の出どころが全員、後の鍵にも後の行で生きている票を持つ物。"""
    at = {(int(k["ID"]), n["位置"]): n["句"] for k in state["保存"]["行"] for n in k["ほかの名詞"]}
    extra, used, drop = [], [], []
    for ln in links:
        late, early = at.get(tuple(ln["後"])), at.get(tuple(ln["前"]))
        if late is None or early is None or late == early or not (late in base["問いの物"] or early in base["問いの物"]):
            continue
        extra += [k for k in (late, early) if k not in base["問いの物"] and k not in extra]
        new = {e["出どころ"]: int(e["ID"]) for p, es in state["鍵"].items() if p[0] == late for e in es if not e.get("取り下げ")}
        gone = [p for p, es in state["鍵"].items() if p[0] == early
                and [e for e in es if not e.get("取り下げ")]
                and all(e["出どころ"] in new and new[e["出どころ"]] > int(e["ID"]) for e in es if not e.get("取り下げ"))]
        drop += [p for p in gone if p not in drop]
        used.append(dict(後=list(ln["後"]), 前=list(ln["前"]), 後の鍵=late, 前の鍵=early, 置き換えた組=[list(p) for p in gone]))
    return extra, used, drop


def read(state, question, parse, links=None):
    """問いは状態を変えない。支持・差・比は丸めない。
    links（既定は無し。掲示板 #741 の開発用の比較）: 出来事の控えで終わりまで辿れた経路。読み出しの時だけ使う。状態・票は変えない。
      経路でつながった 2 つの鍵を同じ物として読み、同じ出どころが後の行で後の鍵に票を入れていれば、前の鍵の組は支持に数えない（更新と同じ考え。取り下げは記録しない）。"""
    base = W.read(state["保存"], question, parse, mark=state.get("修飾", False))
    used, drop = [], []
    if links is not None:
        extra, used, drop = _linked(state, base, links)
        if extra:
            base = W.read(state["保存"], question, parse, mark=state.get("修飾", False), extra=extra)
    ves, amp = state["器"], T.decode(state)
    cands = []
    for h in base["履歴"]:
        for p in h["場所"]:
            if p["表示"] not in cands:
                cands.append(p["表示"])
    out = []
    for c in cands:
        ps = [p for p in amp if p[1] == c and p[0] in base["問いの物"] and p not in drop]
        out.append(dict(場所=c, 支持=sum(float(amp[p][-1]) for p in ps) / float(ves.a[-1]),
                        出典=[dict(組=list(p), 行=state["鍵"][p]) for p in ps],
                        不明の出典=[u for k, us in state["不明"].items() for u in us
                               if k.split("\t")[1] == c and k.split("\t")[0] in base["問いの物"]],
                        場所の行=[h["ID"] for h in base["履歴"] if any(p["表示"] == c for p in h["場所"])]))
    rank = sorted(out, key=lambda d: -d["支持"])
    gap = rank[0]["支持"] - rank[1]["支持"] if len(rank) > 1 else None
    ratio = (rank[0]["支持"] / rank[1]["支持"] if rank[1]["支持"] > 0 else None) if len(rank) > 1 else None
    if not rank:
        status, ans = T.NONE, []
    elif len(rank) == 1:
        status, ans = T.ONE, [rank[0]["場所"]]
    elif gap >= T.MARGIN:
        status, ans = T.HAVE, [rank[0]["場所"]]
    else:
        status, ans = T.SPLIT, []
    res = dict(問い=question, 問いの物=base["問いの物"], 数え方=state["数え方"], 状態=status, 答え=ans, 候補=out,
               支持の差=gap, 支持の比=ratio, 刻み=int(ves.t))
    if links is not None:
        res["経路の使用"] = used
    return res
