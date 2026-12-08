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
未対応: 名の無い伝聞（「人から聞いた」）、物が主語の説明、報告の後に来る説明、離れた行の説明、説明が別の報告に掛かる場合、同じ人の言い換えた名。
手で置いた値: 説明は「すぐ次の行」だけ、人の決め方 3 つ、主語のラベル SUBJ、補助の係り方 FIXED、「の」。ほかは既存の部品の値のまま。
乱数なし。
"""
from __future__ import annotations

import copy

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_where as W
import i49zzzzz_think_wave as T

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


def new(mode, dims=T.RC.DIMS, update=False, skip_neg=False):
    assert mode in MODES
    return dict(T.new(dims), 数え方=mode, 話者=[], 説明={}, 直前=None, 不明={}, 更新=bool(update), 票={}, 否定を除く=bool(skip_neg))


def receive(state, line, parse):
    """line = {ID, 文}。→ 新しい状態（元は変えない）。"""
    st = copy.deepcopy(state)
    who = T.speaker_of(line["文"])
    before = len(st["保存"]["行"])
    st["保存"] = W.keep([line], parse, state=st["保存"])
    pairs, skipped = [], False
    for row in st["保存"]["行"][before:]:
        if st["否定を除く"] and (row["否定"] or row["疑問"]):
            skipped = True
            continue
        for n in row["ほかの名詞"]:
            if n["句"] != who:
                pairs += [(n["句"], p["表示"]) for p in row["場所"]]
    steps = []
    if not pairs and skipped:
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
            heard = 0
            for s in srcs:
                if (s,) + pair in st["聞いた"]:
                    steps.append(dict(組=list(pair), 出どころ=s, した事="数えない（同じ出どころ）"))
                    continue
                vote = st["票"].get((s, pair[0])) if st["更新"] else None
                if vote is not None and vote["ID"] != line["ID"]:                 # 前の行の票。同じ行の中の別の場所は取り下げない
                    for place in [x for x in vote["場所"] if x != pair[1]]:
                        st["聞いた"].discard((s, pair[0], place))
                        for e in st["鍵"][(pair[0], place)]:
                            if e["出どころ"] == s and not e.get("取り下げ"):
                                e["取り下げ"] = line["ID"]
                        st["器"].hear(-T.key_of(pair[0], place, dims=st["器"].D))
                        steps.append(dict(組=[pair[0], place], 出どころ=s, した事="取り下げた（同じ出どころの新しい報告）"))
                    vote = None
                if st["更新"]:
                    st["票"][(s, pair[0])] = dict(ID=line["ID"], 場所=(vote["場所"] if vote else []) + [pair[1]])
                st["聞いた"].add((s,) + pair)
                st["鍵"].setdefault(pair, []).append(dict(ID=line["ID"], 話者=who, 出どころ=s, 説明の行=ex["ID"] if ex else None))
                st["器"].hear(T.key_of(*pair, dims=st["器"].D))
                heard += 1
                steps.append(dict(組=list(pair), 出どころ=s, した事="聞かせた"))
            if not srcs:
                st["不明"].setdefault("\t".join(pair), []).append(dict(ID=line["ID"], 話者=who, 説明の行=ex["ID"], 理由=ex["読み"]["理由"]))
                steps.append(dict(組=list(pair), 出どころ=None, した事="数えない（出どころ不明）"))
            if not heard:
                st["器"].tick()
    if who is not None and who not in st["話者"]:
        st["話者"].append(who)
    st["直前"] = line["ID"]
    st["記録"].append(dict(ID=line["ID"], 話者=who, 刻み=steps))
    return st


def read(state, question, parse):
    """問いは状態を変えない。支持・差・比は丸めない。"""
    base = W.read(state["保存"], question, parse)
    ves, amp = state["器"], T.decode(state)
    cands = []
    for h in base["履歴"]:
        for p in h["場所"]:
            if p["表示"] not in cands:
                cands.append(p["表示"])
    out = []
    for c in cands:
        ps = [p for p in amp if p[1] == c and p[0] in base["問いの物"]]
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
    return dict(問い=question, 問いの物=base["問いの物"], 数え方=state["数え方"], 状態=status, 答え=ans, 候補=out,
                支持の差=gap, 支持の比=ratio, 刻み=int(ves.t))
