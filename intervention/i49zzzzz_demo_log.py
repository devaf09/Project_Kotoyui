"""I49zzzzz 段 5 の下調べ: 短い実演日誌で教えた「物・動作 → 作業」を、返事から読み出せるか（研究担当の案 = 掲示板 #102。未確定の試し）。

run151 で、人は最後の一言の物や動作から、どちらの作業への答えかを全部読めたが、今の部品は一つも対として読めなかった。
「知識そのものが無い」のか「有っても読み出せない」のかを分けるために、プロジェクトの中で書いた短い日誌（作業の名前と、そこで触る物・する動作・結果）を経験として渡す。
これは「教えた関係を使えるか」の診断で、自然な会話から自力で覚えた証拠ではない。

経験の 2 つの版（同じ読み出しで比べる）:
  上限 = 日誌の書き手が書き添えた短い句（「物を動作する」）から鍵を取る。 自動 = 日誌の本文そのものから鍵を取る。
鍵（どちらの版も同じ取り方）:
  物 = 名詞の見出し語。 動作 = 述語（VERB・ADJ）の見出し語。 組 = (名詞, 述語) の係り受け（名詞が述語に掛かる、または述語が連体修飾で名詞に掛かる）。
  作業ごとに、鍵 → その鍵が出た日誌の数、をためる。
読み出し:
  返事（最終発話）から同じ取り方で鍵を取り、候補ごとに「返事の鍵が、その作業の日誌に出た数」を足す。
  点差 = 候補 1 の点 − 候補 2 の点。正なら候補 1、負なら候補 2、0 なら保留。しきい値は置かない。
  両方の作業の日誌に同じだけ出る物や動作は、点差に効かない（作業ごとの日誌の数をそろえる前提）。
  種類: 物だけ / 動作だけ / 組だけ / 物と動作と組の和 / 和を物と動作が揃って支える時だけ（和が選んだ側を、物だけ・動作だけの両方が同じ側で支える時だけ答える。ほかは保留）。
対照: 作業札の入れ替え = 各作業に、次の対の同じ位置の作業の日誌を結ぶ。関係の無い日誌なので、点差はほぼ 0（保留）になるはず。

手で置いた物: 鍵の取り方、日誌の数で数える事（出た回数ではなく）、和の重み（全部 1）。照合は見出し語が同じ時だけ（言い換えは拾わない）。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzs_bind_state as SB
import i49zzzzz_task_reference as R

NOUNS = ("NOUN", "PROPN")
PRED = ("VERB", "ADJ")
AGREE = "和を物と動作が揃って支える時だけ"
KINDS = ("物だけ", "動作だけ", "組だけ", "物と動作と組の和", AGREE)
PARTS = {"物だけ": ("物",), "動作だけ": ("動作",), "組だけ": ("組",), "物と動作と組の和": ("物", "動作", "組")}
SWAP = "作業札の入れ替え"


def keys(toks):
    """語の並び [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)] → dict(物, 動作, 組)。"""
    by = {t[0]: t for t in toks}
    out = dict(物={t[1] for t in toks if t[2] in NOUNS}, 動作={t[1] for t in toks if t[2] in PRED}, 組=set())
    for t in toks:
        h = by.get(t[3])
        if h is None or h[0] == t[0]:
            continue
        if t[2] in NOUNS and h[2] in PRED:
            out["組"].add((t[1], h[1]))
        elif t[2] in PRED and t[4].lower().startswith("acl") and h[2] in NOUNS:
            out["組"].add((h[1], t[1]))
    return out


def memory(entries):
    """entries = [dict(作業, 語の並びたち=[語の並び, …])]（1 つの日誌 = 1 つの entry）。→ {作業: dict(物=Counter, 動作=Counter, 組=Counter, 日誌=数)}。"""
    mem = {}
    for e in entries:
        m = mem.setdefault(e["作業"], dict(物=Counter(), 動作=Counter(), 組=Counter(), 日誌=0))
        m["日誌"] += 1
        got = dict(物=set(), 動作=set(), 組=set())
        for toks in e["語の並びたち"]:
            for k, v in keys(toks).items():
                got[k] |= v
        for k, v in got.items():
            m[k].update(v)
    return mem


def points(rk, mem, task, kind):
    m = mem.get(task)
    return 0 if m is None else sum(m[p].get(x, 0) for p in PARTS[kind] for x in rk[p])


def read(row, mem, kind, relabel=None):
    """→ (対象 / 保留, 点差（候補の並びの 1 番目 − 2 番目）, 返事の鍵がどちらかの作業の日誌に有ったか)。relabel = {作業: 日誌を借りる作業}（対照）。"""
    rk = keys(row["発話"][-1][2])
    a, b = row["候補"]

    def diff(k):
        pa, pb = (points(rk, mem, (relabel or {}).get(c, c), k) for c in (a, b))
        return pa - pb, pa + pb
    if kind == AGREE:                                              # 和が選んだ側を、物だけ・動作だけの両方が支える時だけ答える（研究担当の案 = #106。調整はしない）
        (d, tot), (dn, _), (dv, _) = diff("物と動作と組の和"), diff("物だけ"), diff("動作だけ")
        ok = (d > 0 and dn > 0 and dv > 0) or (d < 0 and dn < 0 and dv < 0)
        return (a if d > 0 else b) if ok else R.UNDECIDABLE, (d if ok else 0), tot > 0
    d, tot = diff(kind)
    pa, pb = tot, 0
    return (a if d > 0 else (b if d < 0 else R.UNDECIDABLE)), d, (pa + pb) > 0


def matched(row, mem, task):
    """返事の鍵の内、その作業の日誌に有る物。→ dict(物=[…], 動作=[…], 組=[…])（語そのもの。数える時は長さだけを出す）。"""
    rk = keys(row["発話"][-1][2])
    m = mem.get(task)
    return {p: sorted(x if isinstance(x, str) else "＋".join(x) for x in rk[p] if m is not None and m[p].get(x, 0) > 0) for p in ("物", "動作", "組")}


def evidence(evals, mem, kind="物と動作と組の和"):
    """根拠の語の表（語が入るので、材料と同じ扱い。リポジトリや外には出さない）。→ [dict(ID, 対, 版, 判定, 点差, 候補 1 と一致, 候補 2 と一致)]。"""
    out = []
    for r in evals:
        t, d, _ = read(r, mem, kind)
        a, b = r["候補"]
        j = "保留" if t in R.HOLDS else ("当たり" if t == r["正解対象"] else "誤対象")
        fmt = lambda c: " ".join(f"{p}:{'・'.join(v)}" for p, v in matched(r, mem, c).items() if v)
        out.append({"ID": r["ID"], "対": r["対"], "版": r["版"], "判定": j, "選んだ作業": "" if t in R.HOLDS else t, "点差": d, "候補 1": a, "候補 1 と一致": fmt(a), "候補 2": b, "候補 2 と一致": fmt(b)})
    return out


def rotation(evals):
    """対照の作業札: 各作業 → 次の対の同じ位置の作業。"""
    order = []
    for r in evals:
        if r["対"] not in [k for k, _ in order]:
            order.append((r["対"], tuple(r["候補"])))
    n = len(order)
    return {c: order[(i + 1) % n][1][j] for i, (_, cs) in enumerate(order) for j, c in enumerate(cs)} if n > 1 else {}


def flips(evals, reads):
    """reads = {ID: (対象, 点差, 有ったか)}。対ごとに、A 版と B 版で点差がどう動いたか。"""
    by = {(r["対"], r["版"]): r for r in evals}
    pairs = sorted({r["対"] for r in evals})
    out = Counter()
    for k in pairs:
        a, b = by[(k, "A")], by[(k, "B")]
        sa = reads[a["ID"]][1] * (1 if a["候補"][0] == a["正解対象"] else -1)        # A 版の正解の側を正にそろえる
        sb = reads[b["ID"]][1] * (1 if b["候補"][0] == a["正解対象"] else -1)        # 同じ向きで B 版を見る（B 版の正解は負の側）
        if sa > 0 and sb < 0:
            out["点差の符号が正しく替わった対"] += 1
        elif sa < 0 and sb > 0:
            out["点差の符号が逆に替わった対"] += 1
        elif sa != sb:
            out["符号は替わらないが点差が動いた対"] += 1
        else:
            out["点差が動かなかった対"] += 1
    return {k: out.get(k, 0) for k in ("点差の符号が正しく替わった対", "点差の符号が逆に替わった対", "符号は替わらないが点差が動いた対", "点差が動かなかった対")}


def measure(evals, mems):
    """evals = 対の検証の行（対・版・候補・正解対象・発話）。mems = {経験の版の名前: memory}。→ 数だけ。"""
    import i49zzzzz_outside_link as L
    rot = rotation(evals)
    got, extra, rows = {}, {}, {r["ID"]: {} for r in evals}
    for name, mem in mems.items():
        for kind in KINDS:
            for label, rl in ((f"{name}・{kind}", None), (f"{name}・{kind}・{SWAP}", rot)):
                rd = {r["ID"]: read(r, mem, kind, rl) for r in evals}
                got[label] = {i: x[0] for i, x in rd.items()}
                extra[label] = dict(flips(evals, rd), 返事の鍵が日誌に有った会話=sum(x[2] for x in rd.values()))
                for r in evals:
                    x = rd[r["ID"]][0]
                    rows[r["ID"]][label] = "保留" if x in R.HOLDS else ("当たり" if x == r["正解対象"] else "誤対象")
    ps = L.pair_score(evals, got)
    tasks = sorted({c for r in evals for c in r["候補"]})
    bal = {name: {"作業": len(tasks), "日誌の有る作業": sum(t in mem for t in tasks), "作業ごとの日誌の数": dict(sorted(Counter(mem[t]["日誌"] for t in tasks if t in mem).items())),
                  "鍵の種類（物・動作・組）": [sum(len(mem[t][p]) for t in tasks if t in mem) for p in ("物", "動作", "組")]} for name, mem in mems.items()}
    return dict(読み方ごと={m: dict(ps[m], **extra[m]) for m in got}, 経験=bal, 会話=len(evals),
                行ごと=[dict(ID=r["ID"], 対=r["対"], 版=r["版"], 答え=rows[r["ID"]],
                           一致した鍵の数={name: {("正しい側" if c == r["正解対象"] else ("候補" if r["正解対象"] == R.UNDECIDABLE else "もう一方")) + ("" if r["正解対象"] != R.UNDECIDABLE else f" {i + 1}"):
                                                  [len(v) for v in matched(r, mem, c).values()] for i, c in enumerate(r["候補"])} for name, mem in mems.items()}) for r in evals])


# ---- 一致が消えた物を、語板の属性の近さから取り戻す（研究担当の案 = 掲示板 #112。開発の試し） ----
# 日誌・動作・組・和の重みは変えない。物の完全一致もそのまま。
# 返事の物の内、どちらの候補の日誌にも完全一致しなかった物だけを対象にして、候補ごとに「その作業の日誌の物の内で一番近い語」と近さを 1 つずつ取る。
# 換算（測る前に固定）: 近さが大きい方の候補に 1 点（日誌 1 つの一致と同じ重さ）。語板に無い語、候補の日誌の物が語板に 1 つも無い時、同点の時は、加点しない。
# 正解の側や「消えた例」の印は使わない。対照 = 語と属性の向きの対応を、同じ語彙の中で入れ替える（乱数は使わず、決まった並べ替えを複数）。
ATTR = "和＋物の属性"
POS_N = "NOUN"


def attr_points(row, mem, voc):
    """→ (点差の加点（候補 1 − 候補 2）, 記録=[dict(語, 板に有る, 近い語=(候補 1, 候補 2), 近さ=(…), 加点先 か None)])。"""
    rk = keys(row["発話"][-1][2])
    a, b = row["候補"]
    ma, mb = mem.get(a), mem.get(b)
    add, recs = 0, []
    if ma is None or mb is None:
        return 0, recs
    for n in sorted(rk["物"]):
        if ma["物"].get(n, 0) > 0 or mb["物"].get(n, 0) > 0:
            continue                                               # 完全一致が有る物は従来どおり
        sims = voc.near((n, POS_N))
        rec = dict(語=n, 板に有る=sims is not None, 近い語=(None, None), 近さ=(None, None), 加点先=None)
        if sims is not None:
            best = []
            for m in (ma, mb):
                idx = [(float(sims[voc.ix[(w, POS_N)]]), w) for w in sorted(m["物"]) if (w, POS_N) in voc.ix]
                best.append(max(idx) if idx else None)
            if all(x is not None for x in best):
                rec["近い語"], rec["近さ"] = (best[0][1], best[1][1]), (round(best[0][0], 4), round(best[1][0], 4))
                if abs(best[0][0] - best[1][0]) > 1e-6:
                    rec["加点先"] = a if best[0][0] > best[1][0] else b
                    add += 1 if rec["加点先"] == a else -1
        recs.append(rec)
    return add, recs


def read_attr(row, mem, voc):
    """和の点差に、属性の加点を足して選ぶ。→ (対象 / 保留, 点差, 記録)。"""
    _, d, _ = read(row, mem, "物と動作と組の和")
    add, recs = attr_points(row, mem, voc)
    d += add
    a, b = row["候補"]
    return (a if d > 0 else (b if d < 0 else R.UNDECIDABLE)), d, recs


def label(t, gold):
    return "保留" if t in R.HOLDS else ("当たり" if t == gold else "誤対象")


def measure_attr(evals, mem, vocs):
    """vocs = {名前: 語板の語彙}（初めの 1 つが本物、残りは入れ替えの対照）。→ 数だけ。基準 = 今の和。"""
    import i49zzzzz_outside_link as L
    base = {r["ID"]: read(r, mem, "物と動作と組の和")[0] for r in evals}
    got, recs = {"基準（和）": base}, {}
    for name, voc in vocs.items():
        rd = {r["ID"]: read_attr(r, mem, voc) for r in evals}
        got[name] = {i: x[0] for i, x in rd.items()}
        recs[name] = {i: x[2] for i, x in rd.items()}
    clear = [r for r in evals if r["正解対象"] != R.UNDECIDABLE]
    amb = [r for r in evals if r["正解対象"] == R.UNDECIDABLE]
    out = dict(読み方ごと={}, 基準からの移り={}, 物の内訳={})
    ps = L.pair_score(evals, got)
    for m, tg in got.items():
        c = Counter(label(tg[r["ID"]], r["正解対象"]) for r in clear)
        out["読み方ごと"][m] = {"片側に決まる会話": {k: c.get(k, 0) for k in ("当たり", "誤対象", "保留")}, "両方の版で正解した対": ps[m]["両方の版で正解した対"],
                             "どちらにも合う会話": {"保留": sum(tg[r["ID"]] in R.HOLDS for r in amb), "断定": sum(tg[r["ID"]] not in R.HOLDS for r in amb)}}
        if m != "基準（和）":
            mv = Counter(f"{label(base[r['ID']], r['正解対象'])} → {label(tg[r['ID']], r['正解対象'])}" for r in clear if base[r["ID"]] != tg[r["ID"]])
            mv2 = Counter(("保留 → 断定" if base[r["ID"]] in R.HOLDS else "断定 → 保留" if tg[r["ID"]] in R.HOLDS else "断定の向きが替わった") for r in amb if base[r["ID"]] != tg[r["ID"]])
            out["基準からの移り"][m] = {"片側に決まる会話": dict(sorted(mv.items())), "どちらにも合う会話": dict(sorted(mv2.items()))}
            xs = [x for r in evals for x in recs[m][r["ID"]]]
            out["物の内訳"][m] = {"完全一致の無い返事の物": len(xs), "語板に無い": sum(not x["板に有る"] for x in xs),
                               "候補の日誌の物が語板に無くて比べられない": sum(x["板に有る"] and x["近さ"][0] is None for x in xs),
                               "同点で加点せず": sum(x["近さ"][0] is not None and x["加点先"] is None for x in xs), "加点した": sum(x["加点先"] is not None for x in xs),
                               "加点が正しい側（片側に決まる会話）": sum(x["加点先"] == r["正解対象"] for r in clear for x in recs[m][r["ID"]] if x["加点先"] is not None),
                               "加点がもう一方（片側に決まる会話）": sum(x["加点先"] != r["正解対象"] for r in clear for x in recs[m][r["ID"]] if x["加点先"] is not None)}
    first = next(iter(vocs))
    out["行ごと"] = [dict(ID=r["ID"], 対=r["対"], 版=r["版"], 答え={m: label(got[m][r["ID"]], r["正解対象"]) for m in got},
                      属性の加点=[("正しい側" if x["加点先"] == r["正解対象"] else "候補" if r["正解対象"] == R.UNDECIDABLE else "もう一方") if x["加点先"] is not None else ("加点なし" if x["板に有る"] else "語板に無い")
                              for x in recs[first][r["ID"]]]) for r in evals]
    return out, recs[first]


# ---- 本人が一度説明した呼び名を、後の返事の読みに使う（研究担当の案 = 掲示板 #114。run156） ----
# 日誌・動作・組・和の重みは変えない。会話は 3 つの条件で同じ物。替えるのは説明の記録だけ: 説明なし / 正しい説明 / 対応先だけ他の物に替えた説明。
# 記録（note）= dict(話者, 呼び名=名詞の見出し語の集まり, 対応先=名詞の見出し語の集まり, 発言=出典の発言の語の並び)。正解の作業や後の答えは入れない。
# 上限 = 記録の対応をそのまま使う。最後の一言の話者が記録の話者と同じで、呼び名の名詞が全部その一言に在る時だけ、物の鍵の呼び名を対応先に置き換える（足すのではない。二重に数えない）。
# 自動 = 記録の対応は使わず、出典の発言だけを使う。最後の一言の物の内、どちらの候補の日誌にも一致が無く、同じ話者の説明の発言に出ている物を、
#        その発言に一緒に出ている「どちらかの候補の日誌に在る物」に置き換える。語の対応表・しきい値は無い。
#        説明の発言に出る日誌の物（見出し語、重なりは除く）が 1 種類の時だけ置き換える。0 種類や複数の時は置き換えず、元の読み方を使う（研究担当の指定 = #116）。
NOTE_NONE, NOTE_TRUE, NOTE_SWAP = "説明なし", "正しい説明", "交換した説明"
NOTE_KINDS = (NOTE_NONE, NOTE_TRUE, NOTE_SWAP)
ALIAS_COLS = ("上限（記録の対応）", "自動（説明の発言から）", "自動・呼び名の出る文だけ", "自動・係り受けが一意に最短")
# 自動の 3 つの絞り方（研究担当の指定 = 掲示板 #118。run156 の 6 組では開発扱い）。どれも同じ語分割・同じ作業の採点。表記での救済や個別の語の特例は無い。
#   説明の発言から      = 説明の全体に出る日誌の物が 1 種類の時だけ置き換える。
#   呼び名の出る文だけ  = 呼び名（返事の物の内、日誌に無く説明に出ている物）が現れる文の中に出る日誌の物が 1 種類の時だけ。
#   係り受けが一意に最短 = 同じ文の日誌の物の内、呼び名の語までの係り受けの道のりが一番短い物が 1 つに決まる時だけ。同点・道が無い・呼び名が見付からない時は置き換えない。
# 文 = 係り受けの木（根まで辿って同じ根に着く語の集まり）。


def _root(by, i):
    seen = set()
    while i in by and by[i][3] in by and by[i][3] != i and i not in seen:
        seen.add(i)
        i = by[i][3]
    return i


def _chain(by, i):
    out = [i]
    while by[out[-1]][3] in by and by[out[-1]][3] not in out:
        out.append(by[out[-1]][3])
    return out


def _dist(by, i, j):
    ci, cj = _chain(by, i), _chain(by, j)
    common = [x for x in ci if x in cj]
    return None if not common else ci.index(common[0]) + cj.index(common[0])


def narrow(toks, hit, known, col):
    """説明の発言の語の並びから、置き換え先の候補（見出し語、重なり無し）を絞る。→ (候補語, 選んだ語 か None)。"""
    by = {t[0]: t for t in toks}
    nouns = [t for t in toks if t[2] in NOUNS]
    src = [t for t in nouns if t[1] in hit]
    if col == ALIAS_COLS[1]:
        cand = sorted({t[1] for t in nouns if known(t[1])})
        return cand, (cand[0] if len(cand) == 1 else None)
    roots = {_root(by, t[0]) for t in src}
    same = [t for t in nouns if known(t[1]) and _root(by, t[0]) in roots]
    cand = sorted({t[1] for t in same})
    if col == ALIAS_COLS[2]:
        return cand, (cand[0] if len(cand) == 1 else None)
    best = {}
    for t in same:
        ds = [d for d in (_dist(by, t[0], x[0]) for x in src) if d is not None]
        if ds:
            best[t[1]] = min(min(ds), best.get(t[1], 10 ** 9))
    if not best:
        return cand, None
    m = min(best.values())
    top = [w for w, d in best.items() if d == m]
    return cand, (top[0] if len(top) == 1 else None)
SUM = "物と動作と組の和"


def alias_keys(row, mem, note, col):
    """→ (返事の鍵（置き換えた後）, 置き換えたか, 記録=dict(候補語, 選んだ語)。語が入るので、記録は数える時にだけ使う)。"""
    who, _, toks = row["発話"][-1]
    rk = keys(toks)
    info = dict(候補語=[], 選んだ語=[])
    if note is None or who != note["話者"]:
        return rk, False, info
    if col == ALIAS_COLS[0]:
        al = set(note["呼び名"])
        info["候補語"] = sorted(note["対応先"])
        if not al or not al <= rk["物"]:
            return rk, False, info
        rk["物"] = (rk["物"] - al) | set(note["対応先"])
        info["選んだ語"] = sorted(note["対応先"])
        return rk, True, info
    ms = [mem.get(c) for c in row["候補"]]
    known = lambda n: any(m is not None and m["物"].get(n, 0) > 0 for m in ms)
    said = keys(note["発言"])["物"]
    hit = {n for n in rk["物"] if not known(n) and n in said}
    cand, pick = narrow(note["発言"], hit, known, col) if hit else (sorted(n for n in said if known(n)), None)
    info["候補語"] = cand
    if pick is None:
        return rk, False, info
    rk["物"] = (rk["物"] - hit) | {pick}
    info["選んだ語"] = [pick]
    return rk, True, info


def read_alias(row, mem, note, col):
    """→ (対象 / 保留, 点差, 置き換えたか, 記録)。"""
    rk, used, info = alias_keys(row, mem, note, col)
    a, b = row["候補"]
    d = points(rk, mem, a, SUM) - points(rk, mem, b, SUM)
    return (a if d > 0 else (b if d < 0 else R.UNDECIDABLE)), d, used, info


def measure_alias(evals, mem, notes, groups=None):
    """evals = 対の行（版 A = 呼び名を再使用、版 B = 同じ動作で別の物）。notes = {条件: {対: 記録}}（説明なしは空）。→ 数だけ。"""
    out = dict(読み方ごと={}, 説明なしからの移り={}, 行ごと=[])
    rows, recs = {r["ID"]: {} for r in evals}, {}
    names = {"A": "呼び名を再使用する版", "B": "同じ動作で別の物の版"}
    c3 = lambda xs: {k: sum(x == k for x in xs) for k in ("当たり", "誤対象", "保留")}
    for col in ALIAS_COLS:
        base = None
        for kind in NOTE_KINDS:
            rd = {r["ID"]: read_alias(r, mem, notes.get(kind, {}).get(r["対"]), col) for r in evals}
            lab = {r["ID"]: label(rd[r["ID"]][0], r["正解対象"]) for r in evals}
            name = f"{col}・{kind}"
            pairs = sorted({r["対"] for r in evals})
            ok = {(r["対"], r["版"]): lab[r["ID"]] == "当たり" for r in evals}
            o = {names[v]: c3([lab[r["ID"]] for r in evals if r["版"] == v]) for v in ("A", "B")}
            o["両方の版で正解した対"] = f"{sum(ok.get((k, 'A'), False) and ok.get((k, 'B'), False) for k in pairs)} / {len(pairs)}"
            o["置き換えが起きた会話"] = {names[v]: sum(rd[r["ID"]][2] for r in evals if r["版"] == v) for v in ("A", "B")}
            if kind != NOTE_NONE:                                  # 置き換え先が、その条件の記録の対応先どおりか（再使用の版）
                want = lambda r: sorted(notes[kind][r["対"]]["対応先"]) if r["対"] in notes.get(kind, {}) else None
                o["置き換え先（再使用の版）"] = {"意図どおり": sum(rd[r["ID"]][2] and rd[r["ID"]][3]["選んだ語"] == want(r) for r in evals if r["版"] == "A"),
                                       "別の物": sum(rd[r["ID"]][2] and rd[r["ID"]][3]["選んだ語"] != want(r) for r in evals if r["版"] == "A"),
                                       "置き換えなし": sum(not rd[r["ID"]][2] for r in evals if r["版"] == "A")}
                if groups:                                         # 説明の型（対ごと）で分けた、再使用の版の答えと置き換え先
                    o["説明の型ごと（再使用の版）"] = {g: dict(c3([lab[r["ID"]] for r in evals if r["版"] == "A" and groups.get(r["対"]) == g]),
                                                   意図どおりの置き換え=sum(rd[r["ID"]][2] and rd[r["ID"]][3]["選んだ語"] == want(r) for r in evals if r["版"] == "A" and groups.get(r["対"]) == g),
                                                   別の物への置き換え=sum(rd[r["ID"]][2] and rd[r["ID"]][3]["選んだ語"] != want(r) for r in evals if r["版"] == "A" and groups.get(r["対"]) == g))
                                           for g in sorted(set(groups.values()))}
                o["説明の発言に出た日誌の物の種類（再使用の版）"] = dict(sorted(Counter(len(rd[r["ID"]][3]["候補語"]) for r in evals if r["版"] == "A").items()))
            recs[name] = {r["ID"]: rd[r["ID"]] for r in evals}
            out["読み方ごと"][name] = o
            if kind == NOTE_NONE:
                base = lab
            else:
                out["説明なしからの移り"][name] = {names[v]: dict(sorted(Counter(f"{base[r['ID']]} → {lab[r['ID']]}" for r in evals if r["版"] == v and base[r["ID"]] != lab[r["ID"]]).items())) for v in ("A", "B")}
            for r in evals:
                rows[r["ID"]][name] = lab[r["ID"]]
    out["行ごと"] = [dict(ID=r["ID"], 対=r["対"], 版=r["版"], 答え=rows[r["ID"]]) for r in evals]
    return out, recs


# ---- 説明の発言を、会話の中から自分で見付ける（研究担当の指定 = 掲示板 #121。run158 の 8 組を使った開発） ----
# 入力は、会話（発話と話者）・候補・日誌だけ。どれが説明かの番号や、場面の表の呼び名は渡さない。
# 拾う語 = 最後の返事の物の内、どちらの候補の日誌にも無く、同じ話者の前の発話に出ている物。該当発言 = 同じ話者の前の発話で、拾う語が出ている物。
# 基準「最近の該当発言」= 一番新しい該当発言を説明と見なす。
# 見分け「教わった動作の文ではない発言」= 拾う語を治める述語（係り受けを上に辿って最初に当たる VERB・ADJ）が、日誌で教わった動作（全部の作業の日誌の動作）である発言は、
#   「その物で作業をした話」と見て説明から外す。治める述語が無い、または教わった動作でない発言だけを説明の候補にする。語の一覧・しきい値は置かない。
#   説明の候補が無い時、候補が複数で選ぶ物が食い違う時は、置き換えない（元の読み方）。
# 該当発言の中で置き換え先を選ぶ所（係り受けが一意に最短）と、作業の採点は run158 のまま。
FIND_MODES = ("最近の該当発言", "教わった動作の文ではない発言", "見本と同じ係り受けの道")
# 見本と同じ係り受けの道（研究担当の指定 = 掲示板 #124）: 既に有る説明の例から、呼び名と指す物の間の係り受けの道を取り、両端の名詞は伏せて、掛かり方の名前と向きの並びだけを覚える。
#   会話の該当発言でも、拾う語と「その発言から選ぶ物（係り受けが一意に最短。固定）」の間の道を取り、覚えた並びと同じ時だけ説明の候補にする。
#   語は足さない。道の長さや一致の条件は、結果を見てから変えない。正解の対応を使うのは、見本を作る時だけ。


def dep_path(toks, src, dst):
    """src・dst = 見出し語の集まり。両者の名詞の間で一番短い道を、「↑掛かり方」「↓掛かり方」の並びにする（無ければ None）。"""
    by = {t[0]: t for t in toks}
    best = None
    for a in (t for t in toks if t[2] in NOUNS and t[1] in src):
        for b in (t for t in toks if t[2] in NOUNS and t[1] in dst):
            ca, cb = _chain(by, a[0]), _chain(by, b[0])
            common = [x for x in ca if x in cb]
            if a[0] == b[0] or not common:
                continue
            ia, ib = ca.index(common[0]), cb.index(common[0])
            path = tuple(f"↑{by[n][4].lower()}" for n in ca[:ia]) + tuple(f"↓{by[n][4].lower()}" for n in reversed(cb[:ib]))
            if best is None or len(path) < len(best):
                best = path
    return None if best is None else " ".join(best)


def learn_paths(samples):
    """samples = [dict(発言=語の並び, 呼び名=見出し語の集まり, 対応先=見出し語の集まり)]。→ (道の集まり, 道が取れた見本の数)。"""
    got = [dep_path(x["発言"], set(x["呼び名"]), set(x["対応先"])) for x in samples]
    return {g for g in got if g is not None}, sum(g is not None for g in got)


def _governor(by, t):
    """語 t を治める述語の見出し語（無ければ None）。"""
    seen, i = set(), t[3]
    while i in by and i not in seen:
        if by[i][2] in PRED:
            return by[i][1]
        seen.add(i)
        i = by[i][3]
    return None


def find_note(row, mem, mode, paths=None, any_speaker=False):
    """→ dict(拾った語, 該当発言=[番号…], 選んだ発言 か None, 選んだ物 か None)。番号は 1 始まり。"""
    who, _, toks = row["発話"][-1]
    rk = keys(toks)
    ms = [mem.get(c) for c in row["候補"]]
    known = lambda n: any(m is not None and m["物"].get(n, 0) > 0 for m in ms)
    actions = {v for m in mem.values() for v in m["動作"]}
    prev = [(k, u[2]) for k, u in enumerate(row["発話"][:-1], 1) if any_speaker or u[0] == who]   # any_speaker = 話者を見ない比べ用（#129）
    hit = {n for n in rk["物"] if not known(n) and any(n in keys(t)["物"] for _, t in prev)}
    out = dict(拾った語=sorted(hit), 該当発言=[], 選んだ発言=None, 選んだ物=None)
    cands = [(k, t) for k, t in prev if hit & keys(t)["物"]]
    out["該当発言"] = [k for k, _ in cands]
    if not cands:
        return out
    pick_of = lambda t: narrow(t, hit & keys(t)["物"], known, ALIAS_COLS[3])[1]
    if mode == FIND_MODES[0]:
        k, t = cands[-1]
        out["選んだ発言"], out["選んだ物"] = k, pick_of(t)
        return out
    ok = []
    out["該当発言の様子"] = {}                                      # 番号 → (治める述語たち, 外したか, その発言から選べる物)。開発で原因を見る用（語が入る）
    for k, t in cands:
        by = {x[0]: x for x in t}
        p = pick_of(t)
        if mode == FIND_MODES[2]:
            govs = [dep_path(t, hit & keys(t)["物"], {p})] if p is not None else [None]
            drop = govs[0] is None or govs[0] not in (paths or ())
        else:
            govs = [_governor(by, x) for x in t if x[2] in NOUNS and x[1] in hit]
            drop = any(g in actions for g in govs)
        out["該当発言の様子"][k] = (govs, drop, p)
        if not drop and p is not None:
            ok.append((k, p))
    if ok and len({p for _, p in ok}) == 1:
        out["選んだ発言"], out["選んだ物"] = ok[-1]
    return out


def read_found(row, mem, mode, paths=None, any_speaker=False):
    """→ (対象 / 保留, 点差, 記録)。"""
    info = find_note(row, mem, mode, paths, any_speaker)
    rk = keys(row["発話"][-1][2])
    if info["選んだ物"] is not None:
        rk["物"] = (rk["物"] - set(info["拾った語"])) | {info["選んだ物"]}
    a, b = row["候補"]
    d = points(rk, mem, a, SUM) - points(rk, mem, b, SUM)
    return (a if d > 0 else (b if d < 0 else R.UNDECIDABLE)), d, info


def measure_found(evals, mem, gold, want, paths=None):
    """gold = {ID: dict(条件, 本物=発言番号 か None, 言及=発言番号 か None)}。want = {対: 意図した対応先（見出し語の集まり）}。→ (数, 件ごとの記録)。"""
    out, recs = dict(読み方ごと={}, 行ごと=[]), {}
    rows = {r["ID"]: {} for r in evals}
    conds = sorted({g["条件"] for g in gold.values()})
    c3 = lambda xs: {k: sum(x == k for x in xs) for k in ("当たり", "誤対象", "保留")}
    for mode in (FIND_MODES if paths is not None else FIND_MODES[:2]):
        rd = {r["ID"]: read_found(r, mem, mode, paths) for r in evals}
        recs[mode] = rd
        lab = {r["ID"]: label(rd[r["ID"]][0], r["正解対象"]) for r in evals}
        o = {}
        for c in conds:
            sub = [r for r in evals if gold[r["ID"]]["条件"] == c]
            A, B = [r for r in sub if r["版"] == "A"], [r for r in sub if r["版"] == "B"]
            sel = lambda r: rd[r["ID"]][2]["選んだ発言"]
            obj = lambda r: rd[r["ID"]][2]["選んだ物"]
            right = lambda r: obj(r) is not None and [obj(r)] == sorted(want.get(r["対"], ()))
            o[c] = {"呼び名を再使用する版": dict(c3([lab[r["ID"]] for r in A]),
                                         語を拾えた=sum(bool(rd[r["ID"]][2]["拾った語"]) for r in A),
                                         本物の説明を選んだ=sum(sel(r) is not None and sel(r) == gold[r["ID"]]["本物"] for r in A),
                                         本物の説明から意図どおりの物=sum(sel(r) is not None and sel(r) == gold[r["ID"]]["本物"] and right(r) for r in A),
                                         単なる言及を選んだ=sum(sel(r) is not None and sel(r) == gold[r["ID"]]["言及"] for r in A),
                                         単なる言及から対応を作った=sum(sel(r) is not None and sel(r) == gold[r["ID"]]["言及"] and obj(r) is not None for r in A),
                                         その他の発言を選んだ=sum(sel(r) is not None and sel(r) not in (gold[r["ID"]]["本物"], gold[r["ID"]]["言及"]) for r in A),
                                         選択なし=sum(sel(r) is None for r in A),
                                         意図と違う物に置き換えた=sum(obj(r) is not None and not right(r) for r in A)),
                    "同じ動作で別の物の版": dict(c3([lab[r["ID"]] for r in B]), 置き換えが起きた=sum(obj(r) is not None for r in B))}
            if mode != FIND_MODES[0]:                              # 本物の説明・単なる言及が、見分けでどう扱われたか（再使用の版）
                def state(r, key):
                    k = gold[r["ID"]][key]
                    if k is None:
                        return None
                    v = rd[r["ID"]][2].get("該当発言の様子", {}).get(k)
                    if v is None:
                        return "該当発言に成らない（拾う語が出ていない）"
                    govs, drop, p = v
                    if mode == FIND_MODES[2]:
                        return "物を選べない" if p is None else ("外した（見本に無い道）" if drop else "通した（見本と同じ道）・物を選べた")
                    if drop:
                        return "外した（教わった動作が治める）"
                    kind = "治める述語が無い" if all(g is None for g in govs) else "治める述語は教わっていない動作"
                    return f"通した（{kind}）・" + ("物を選べた" if p is not None else "物を選べない")
                for key, name in (("本物", "本物の説明の扱い"), ("言及", "単なる言及の扱い")):
                    o[c]["呼び名を再使用する版"][name] = dict(sorted(Counter(x for x in (state(r, key) for r in A) if x is not None).items()))
        out["読み方ごと"][mode] = o
        for r in evals:
            rows[r["ID"]][mode] = lab[r["ID"]]
    out["行ごと"] = [dict(ID=r["ID"], 対=r["対"], 版=r["版"], 条件=gold[r["ID"]]["条件"], 答え=rows[r["ID"]]) for r in evals]
    return out, recs


# ---- 同じ呼び名を、2 人の話者が別々の物の意味で説明した時、話者を区別して使えるか（研究担当の指定 = 掲示板 #129。run162） ----
# 同じ履歴・同じ文面の返事で、最後の話者だけを替える: 甲が言う版（正解 = 甲の作業）、乙が言う版（正解 = 乙の作業）、どちらも説明していない第三者が言う版（正しいのは、誰の対応も借りない事）。
# 比べる読み方: 同じ話者に限る（今の方式）/ 話者を見ない（他の決まりは同じ）/ 参照（正しい対応を話者ごとに渡す）。見本・物の選び方・競合の時の保留・採点は固定。
WHO_MODES = ("同じ話者に限る", "話者を見ない", "参照（対応を話者ごとに渡す）")


def _who_numbers(evals, meta, want, rd):
    """話者の試し（#129・#138）の数え。rd = {ID: (対象 / 保留, 点差, dict(選んだ物, …))}。→ (数, {ID: 使った対応})。"""
    other = {"甲": "乙", "乙": "甲"}
    def kind(r):
        m, p = meta[r["ID"]], rd[r["ID"]][2]["選んだ物"]
        if p is None:
            return "置き換えなし"
        w = want[m["場面"]]
        if m["役"] in other:
            return "本人の対応" if p in w[m["役"]] else ("他人の対応" if p in w[other[m["役"]]] else "別の物")
        return "借りた（甲か乙の対応）" if (p in w["甲"] or p in w["乙"]) else "別の物"
    pq = [r for r in evals if meta[r["ID"]]["役"] in other]
    third = [r for r in evals if meta[r["ID"]]["役"] not in other]
    lab = {r["ID"]: label(rd[r["ID"]][0], r["正解対象"]) for r in pq}
    cnt = lambda xs, ks: {k: sum(x == k for x in xs) for k in ks}
    scenes = sorted({m["場面"] for m in meta.values()})
    orders = sorted({m["順"] for m in meta.values()})
    own = {(meta[r["ID"]]["場面"], meta[r["ID"]]["順"], meta[r["ID"]]["役"]): kind(r) == "本人の対応" for r in pq}
    hit = {(meta[r["ID"]]["場面"], meta[r["ID"]]["順"], meta[r["ID"]]["役"]): lab[r["ID"]] == "当たり" for r in pq}
    sw = {(s, o): own.get((s, o, "甲"), False) and own.get((s, o, "乙"), False) for s in scenes for o in orders}
    key = lambda s, o: tuple(kind(r) for r in sorted((r for r in evals if meta[r["ID"]]["場面"] == s and meta[r["ID"]]["順"] == o), key=lambda r: meta[r["ID"]]["役"]))
    summ = {
        "甲か乙が言う版": dict(会話=len(pq), 使った対応=cnt([kind(r) for r in pq], ("本人の対応", "他人の対応", "別の物", "置き換えなし")), 作業の判定=cnt(list(lab.values()), ("当たり", "誤対象", "保留"))),
        "話者だけを替えた両版で、正しい物に切り替わった（場面 × 順）": f"{sum(sw.values())} / {len(sw)}",
        "話者だけを替えた両版で、作業の判定が両方当たり（場面 × 順）": f"{sum(hit.get((s, o, '甲'), False) and hit.get((s, o, '乙'), False) for s in scenes for o in orders)} / {len(sw)}",
        "説明の順を替えても同じ結果を保てた場面": f"{sum(len({key(s, o) for o in orders}) == 1 for s in scenes)} / {len(scenes)}",
        "場面ごと": {s: {o: {meta[r["ID"]]["役"]: kind(r) + "・" + (lab[r["ID"]] if r["ID"] in lab else ("保留" if rd[r["ID"]][0] in R.HOLDS else "断定"))
                            for r in evals if meta[r["ID"]]["場面"] == s and meta[r["ID"]]["順"] == o} for o in orders} for s in scenes},
        "第三者が言う版": dict(会話=len(third), 使った対応=cnt([kind(r) for r in third], ("借りた（甲か乙の対応）", "別の物", "置き換えなし")),
                          作業の判定={"保留": sum(rd[r["ID"]][0] in R.HOLDS for r in third), "断定": sum(rd[r["ID"]][0] not in R.HOLDS for r in third)})}
    return summ, {r["ID"]: kind(r) for r in evals}


def measure_speakers(evals, mem, meta, want, alias, paths):
    """meta = {ID: dict(場面, 順, 役=甲 / 乙 / 第三者)}。want = {場面: {甲: 見出し語の集まり, 乙: …}}。alias = {場面: 呼び名の見出し語の集まり}。→ (数, 件ごとの記録)。"""
    out, recs = dict(読み方ごと={}, 行ごと=[]), {}
    rows = {r["ID"]: {} for r in evals}
    other = {"甲": "乙", "乙": "甲"}
    for mode in WHO_MODES:
        rd = {}
        for r in evals:
            m = meta[r["ID"]]
            if mode == WHO_MODES[2]:
                note = None if m["役"] not in other else dict(話者=r["発話"][-1][0], 呼び名=set(alias[m["場面"]]), 対応先=set(want[m["場面"]][m["役"]]), 発言=[])
                t, d, used, info = read_alias(r, mem, note, ALIAS_COLS[0])
                rd[r["ID"]] = (t, d, dict(選んだ物=(sorted(info["選んだ語"])[0] if used and info["選んだ語"] else None), 選んだ発言=None, 拾った語=[], 該当発言=[]))
            else:
                rd[r["ID"]] = read_found(r, mem, FIND_MODES[2], paths, any_speaker=(mode == WHO_MODES[1]))
        recs[mode] = rd

        out["読み方ごと"][mode], ks = _who_numbers(evals, meta, want, rd)
        for r in evals:
            rows[r["ID"]][mode] = ks[r["ID"]]
    out["行ごと"] = [dict(ID=r["ID"], 場面=meta[r["ID"]]["場面"], 順=meta[r["ID"]]["順"], 役=meta[r["ID"]]["役"], 使った対応=rows[r["ID"]]) for r in evals]
    return out, recs


# 段 0（研究担当の指定 = 掲示板 #135・#138）: 正しい経験を渡したまま、「別の話者の経験を検索から除く」分岐だけを外し、話者と呼び名を波で結んで読み出す。
# 経験 = (話者, 呼び名, 物)。場面ごとに 甲 と 乙 の 2 つ。どの読み方も候補（場面の 甲 の物・乙 の物、2 つの作業）は同じ。
# 波の作り（`i49zzzs_bind_state` の waves と同じ。乱数は使わない）: 記号ごとに大きさ 1 の位相の波。話者・呼び名・物が複数の見出し語なら、その波を掛け合わせる。
#   記憶 = Σ_経験 波(話者) × 波(呼び名) × 波(物)。聞く時 = 記憶 × 共役(波(最後の話者) × 波(返事の呼び名))、候補の物ごとに 実部(共役(波(物)) · 読んだ波) ÷ 次元。
#   一番大きい物を使う。値が全く同じなら置き換えない。第三者にも同じ決め方（境目は足さない。生の点と差を残す）。
# 手で置いた物（測る前に固定）: 次元 WAVE_DIMS、経験の重み（全部 1）、話者と呼び名を同じ重さで掛ける事、同点（全く同じ値）なら置き換えない事、点は次元で割るだけ（記憶の波は正規化しない）、
#   記号の番号 = 全部の記号を字の順に並べた番号、波の作りの 3 乗（I49zzzs のまま）。
WAVE_MODES = ("同じ話者に限る", "話者を見ない", "波で読み出す（話者と呼び名を結ぶ）", "対照: 波と経験の物を入れ替える", "波で読み出す・境目 (a)", "対照: 入れ替え・境目 (a)")
WAVE_DIMS = 1024
WAVE_FLOOR = 0.5     # 案 (a) の境目: 一つの経験の大きさ 1 と混線 1 / √次元 の間（作りから置いた値。研究担当と決めるまで既定では使わない）


def experiences(evals, meta, want, alias):
    """→ {場面: {役: (話者, 呼び名の集まり, 物の集まり)}}。話者は、その役が最後に言う版の最後の発話の印。"""
    out = {}
    for r in evals:
        m = meta[r["ID"]]
        if m["役"] in ("甲", "乙"):
            out.setdefault(m["場面"], {})[m["役"]] = (r["発話"][-1][0], frozenset(alias[m["場面"]]), frozenset(want[m["場面"]][m["役"]]))
    return out


def _wave_of(syms, table, W):
    v = np.ones(W.shape[1], dtype=np.complex64)
    for x in sorted(syms):
        v = v * W[table[x]]
    return v


def wave_pick(exps, who, said, dims=WAVE_DIMS, swap=False, symbols=None, floor=None):
    """exps = {役: (話者, 呼び名, 物)}。who = 最後の話者、said = 返事の物の見出し語。→ (選んだ役 か None, {役: 点})。
    swap なら、記憶に書く時だけ 甲 と 乙 の物を入れ替える（対照）。呼び名が返事に無ければ読まない。"""
    roles = sorted(exps)
    al = exps[roles[0]][1]
    if not al or not al <= set(said):
        return None, {}
    syms = symbols or sorted({x for e in exps.values() for x in ({e[0]} | e[1] | e[2])} | {who})
    table = {x: k for k, x in enumerate(syms)}
    W = SB.waves(len(syms), dims)
    obj = {k: _wave_of(exps[k][2], table, W) for k in roles}
    put = {k: (roles[1 - j] if swap and len(roles) == 2 else k) for j, k in enumerate(roles)}
    mem = sum(_wave_of({exps[k][0]} | exps[k][1], table, W) * obj[put[k]] for k in roles).astype(np.complex64)
    v = mem * np.conj(_wave_of({who} | al, table, W))
    sc = {k: float(np.real(np.vdot(obj[k], v)) / dims) for k in roles}
    top = max(sc.values())
    best = [k for k in roles if sc[k] == top]
    if floor is not None and not top > floor:                # 案 (a)（掲示板 #141・#142）: 一番大きい点が境目を超え（等しいのは超えない）、かつ首位が一つの時だけ使う。点差ではなく一番大きい点で見る
        return None, sc
    return (best[0] if len(best) == 1 else None), sc


def measure_wave(evals, mem, meta, want, alias, dims=WAVE_DIMS):
    """段 0。→ (数, 件ごとの記録)。件ごとの記録は 役・点・差 だけ（語は入れない）。"""
    exps = experiences(evals, meta, want, alias)
    syms = sorted({x for es in exps.values() for e in es.values() for x in ({e[0]} | e[1] | e[2])} | {r["発話"][-1][0] for r in evals})
    out, rows = dict(読み方ごと={}, 行ごと=[]), {r["ID"]: dict(ID=r["ID"], **meta[r["ID"]], 使った対応={}, 点={}) for r in evals}
    for mode in WAVE_MODES:
        rd = {}
        for r in evals:
            m, (who, _, toks) = meta[r["ID"]], r["発話"][-1]
            es = exps[m["場面"]]
            said = keys(toks)["物"]
            if mode in WAVE_MODES[:2]:
                ok = [k for k, e in sorted(es.items()) if e[1] and e[1] <= said and (mode == WAVE_MODES[1] or e[0] == who)]
                objs = {es[k][2] for k in ok}
                pick, sc = (ok[0] if len(objs) == 1 else None), {}
            else:
                pick, sc = wave_pick(es, who, said, dims, swap=(mode in (WAVE_MODES[3], WAVE_MODES[5])), symbols=syms, floor=(WAVE_FLOOR if mode in WAVE_MODES[4:] else None))
            note = None if pick is None else dict(話者=who, 呼び名=set(es[pick][1]), 対応先=set(es[pick][2]), 発言=[])
            t, d, used, info = read_alias(r, mem, note, ALIAS_COLS[0])
            p = sorted(info["選んだ語"])[0] if used and info["選んだ語"] else None
            rd[r["ID"]] = (t, d, dict(選んだ物=p, 選んだ経験=pick if used else None, 点=sc))
            rows[r["ID"]]["点"][mode] = ({k: round(v, 4) for k, v in sc.items()} | ({"差（甲 − 乙）": round(sc["甲"] - sc["乙"], 4)} if {"甲", "乙"} <= set(sc) else {})) if sc else None
        out["読み方ごと"][mode], ks = _who_numbers(evals, meta, want, rd)
        if mode in (WAVE_MODES[3], WAVE_MODES[5]):
            out["読み方ごと"][mode]["入れ替えで動いた先（甲か乙が言う版）"] = dict(Counter(f"{meta[i]['役']} → {rd[i][2]['選んだ経験'] or 'なし'}の経験" for i in rd if meta[i]["役"] in ("甲", "乙")))
        if mode in WAVE_MODES[2:]:
            gap = lambda xs: [round(abs(rd[i][2]["点"]["甲"] - rd[i][2]["点"]["乙"]), 4) for i in xs if rd[i][2]["点"]]
            pq = [i for i in rd if meta[i]["役"] in ("甲", "乙")]
            th = [i for i in rd if meta[i]["役"] not in ("甲", "乙")]
            out["読み方ごと"][mode]["点差の大きさ"] = dict(甲か乙が言う版=dict(一番小さい=min(gap(pq), default=None), 一番大きい=max(gap(pq), default=None)),
                                                 第三者が言う版=dict(一番小さい=min(gap(th), default=None), 一番大きい=max(gap(th), default=None)))
        for r in evals:
            rows[r["ID"]]["使った対応"][mode] = ks[r["ID"]]
    out["行ごと"] = list(rows.values())
    out["手で置いた物"] = dict(境目_a=f"一番大きい点が {WAVE_FLOOR} を超え、首位が一つの時だけ使う（境目 (a) の 2 方式だけ）", 次元=dims, 経験の重み="全部 1", 話者と呼び名="同じ重さで掛ける", 同点="全く同じ値なら置き換えない", 正規化="点を次元で割るだけ", 記号の番号="字の順", 波の作り="I49zzzs の waves（3 乗）")
    return out, None


# 段 2 の案（掲示板 #146 への返信）: 経験に場所の語を足す。記憶 = Σ 経験・場所の語ごとに 波(話者) × 波(呼び名) × 波(場所の語) × 波(物)。
# 照会は、範囲の名詞の見出し語の内、どれかの経験の場所の語である物を 1 つずつ掛けて解き、候補の物ごとに一番大きい点を取る。
# 場所の項が無い時（範囲に経験の場所の語が無い / 経験に場所の語が無い）は掛けない（話者 × 呼び名 だけの読みと同じ）。
def place_pick(exps, places, who, said, ctx, dims=WAVE_DIMS, swap=False, symbols=None, floor=WAVE_FLOOR):
    """exps = {役: (話者, 呼び名, 物)}、places = {役: 場所の見出し語の集まり}、ctx = 照会の範囲の名詞の見出し語。→ (選んだ役 か None, {役: 点})。
    swap なら、記憶に書く時だけ 甲 と 乙 の場所を入れ替える（対照）。"""
    roles = sorted(exps)
    al = exps[roles[0]][1]
    if not al or not al <= set(said):
        return None, {}
    syms = symbols or sorted({x for e in exps.values() for x in ({e[0]} | e[1] | e[2])} | {who} | {p for ps in places.values() for p in ps} | set(ctx))
    table = {x: k for k, x in enumerate(syms)}
    W = SB.waves(len(syms), dims)
    one = np.ones(dims, dtype=np.complex64)
    obj = {k: _wave_of(exps[k][2], table, W) for k in roles}
    put = {k: (roles[1 - j] if swap and len(roles) == 2 else k) for j, k in enumerate(roles)}
    ctx = set(ctx) & {p for ps in places.values() for p in ps}       # 範囲の名詞の内、どれかの経験の場所の語に成っている物だけ（知らない場所の語は、場面の手掛かりに数えない）
    use_place = bool(ctx) and all(places.get(k) for k in roles)
    mem = np.zeros(dims, dtype=np.complex64)
    for k in roles:
        base = _wave_of({exps[k][0]} | exps[k][1], table, W) * obj[k]
        for p in (sorted(places[put[k]]) if use_place else [None]):
            mem = mem + base * (W[table[p]] if p else one)
    q = np.conj(_wave_of({who} | al, table, W))
    sc = {k: -np.inf for k in roles}
    for n in (sorted(ctx) if use_place else [None]):
        v = mem * q * (np.conj(W[table[n]]) if n else one)
        for k in roles:
            sc[k] = max(sc[k], float(np.real(np.vdot(obj[k], v)) / dims))
    top = max(sc.values())
    best = [k for k in roles if sc[k] == top]
    if floor is not None and not top > floor:
        return None, sc
    return (best[0] if len(best) == 1 else None), sc


PLACE_MODES = ("場所なし・境目 (a)", "場所あり・境目 (a)", "対照: 経験の場所を入れ替え・境目 (a)")
PLACE_FROM = 2       # 照会の範囲 = この番号（0 始まり）の発話から最後の一言まで（2 人の説明の後。手で置いた値）


def measure_place(evals, mem, meta, want, alias, places, dims=WAVE_DIMS, skip_notes=False):
    """段 2（案）。places = {場面: {甲: 場所の見出し語の集まり, 乙: …}}。→ (数, None)。件ごとの記録は 役・点 だけ（語は入れない）。"""
    exps = experiences(evals, meta, want, alias)
    allp = {p for ps in places.values() for v in ps.values() for p in v}
    syms = sorted({x for es in exps.values() for e in es.values() for x in ({e[0]} | e[1] | e[2])} | {r["発話"][-1][0] for r in evals} | allp)
    out, rows = dict(読み方ごと={}, 行ごと=[]), {r["ID"]: dict(ID=r["ID"], **meta[r["ID"]], 使った対応={}, 点={}, 場所の手掛かり=None) for r in evals}
    for mode in PLACE_MODES:
        rd = {}
        for r in evals:
            m, (who, _, toks) = meta[r["ID"]], r["発話"][-1]
            es, pl = exps[m["場面"]], places.get(m["場面"], {})
            said = keys(toks)["物"]
            if skip_notes:                                              # 案（run165 の後、掲示板 #151）: 範囲 = 説明の発話（経験の話者の、最後でない発話）を除く全部
                tellers = {e[0] for e in es.values()}
                span = [u for j, u in enumerate(r["発話"]) if j == len(r["発話"]) - 1 or u[0] not in tellers]
            else:
                span = r["発話"][PLACE_FROM:]
            ctx = set().union(*[keys(u[2])["物"] for u in span]) if mode != PLACE_MODES[0] else set()
            if mode == PLACE_MODES[1]:
                rows[r["ID"]]["場所の手掛かり"] = "在る" if ctx & {p for v in pl.values() for p in v} else "無い"
            pick, sc = place_pick(es, pl, who, said, ctx, dims, swap=(mode == PLACE_MODES[2]), symbols=syms)
            note = None if pick is None else dict(話者=who, 呼び名=set(es[pick][1]), 対応先=set(es[pick][2]), 発言=[])
            t, d, used, info = read_alias(r, mem, note, ALIAS_COLS[0])
            p = sorted(info["選んだ語"])[0] if used and info["選んだ語"] else None
            rd[r["ID"]] = (t, d, dict(選んだ物=p, 選んだ経験=pick if used else None, 点=sc))
            rows[r["ID"]]["点"][mode] = {k: round(v, 4) for k, v in sc.items()} if sc else None
            rows[r["ID"]].setdefault("選んだ候補", {})[mode] = "保留" if t in R.HOLDS else f"候補 {r['候補'].index(t) + 1}"   # 候補の並びの番号（作業の名前は出さない）
            rows[r["ID"]].setdefault("波の候補まで届いた", {})[mode] = bool(sc)
        out["読み方ごと"][mode], ks = _who_numbers(evals, meta, want, rd)
        out["読み方ごと"][mode]["選んだ経験（行の役 → 経験の役）"] = dict(Counter(f"{meta[i]['役']} → {rd[i][2]['選んだ経験'] or 'なし'}" for i in rd))
        for r in evals:
            rows[r["ID"]]["使った対応"][mode] = ks[r["ID"]]
    out["行ごと"] = list(rows.values())
    out["場所の手掛かりが在る会話"] = sum(v["場所の手掛かり"] == "在る" for v in rows.values())
    out["手で置いた物"] = dict(照会の範囲=("説明の発話（経験の話者の、最後でない発話）を除く全部" if skip_notes else f"{PLACE_FROM + 1} 番目の発話から最後の一言まで"), 場所の手掛かり="範囲の名詞の内、どれかの経験の場所の語である物だけ", 点="場所の語ごとに解いた点の一番大きい値",
                         場所の項が無い時="掛けない（話者 × 呼び名 だけと同じ）", 境目_a=f"一番大きい点が {WAVE_FLOOR} を超え、首位が一つの時だけ使う", 次元=dims, 重み="全部 1")
    return out, None
