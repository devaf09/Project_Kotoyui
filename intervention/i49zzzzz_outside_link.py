"""I49zzzzz 段 4 の下調べ: 作業の名前の名詞と、返事の述語が、外の文で係り受けとして一緒に出るかを数える（研究担当の案 (iii) = 掲示板 #99。未確定の試し）。

run150 の後の開発で、会話の中の語の重なりも、語板の属性の近さも、「返事の中身がどちらの作業の話か」を取れなかった。
ここでは、既に手元に有る外の文（語に切って掛かり方を付けた物）から、名詞と述語の係り受けの組を数える。対象を必ず選ばせない。

数える（外の文）:
  組 = (名詞の見出し語, 述語の見出し語)。名詞（NOUN・PROPN）が述語（VERB・ADJ）に掛かる時と、述語が連体修飾（acl）で名詞に掛かる時。
  名詞ごとの組の数、述語ごとの組の数、全部の組の数もためる。
  比 = 生の件数 ÷ (名詞の数 × 述語の数 ÷ 全部の数)。よく出る語どうしが有利にならないように、生の件数と並べて見る。
読む（会話）:
  候補の名詞 = 候補の名前を作る名詞の内、もう一方の候補の名前には無い物。返事の述語 = 最終発話の VERB・ADJ の見出し語。
  根拠 = 候補の名詞と返事の述語の組で、生の件数が min_raw 以上、かつ比が 1 を超える物が 1 つでも有る事。
  片方の候補にだけ根拠が有れば、その候補を返す。両方・どちらも無し・観測不足は保留。
  観測不足 = どちらかの候補の名詞が外の文に一度も出ない、または返事の述語が一つも出ない（「結び付きが無い」とは数えない）。
  返事に述語が無く名詞だけの会話は、別に数える。
対照と比べ役:
  名詞を入れ替えた対照 = 候補の名詞を、外の文での出る数が一番近い別の名詞に替えて、同じ読み方をする。
  同じ会話でだけ答える比べ役 = 係り受けの読み方が答えた会話でだけ、開いている問いの板（新しい方）で答える。ほかは保留。

手で置いた物: 組の取り方（掛かり方を区別しない、acl を入れる）、根拠の決まり（比が 1 を超える、min_raw）、候補の名詞を名前だけから取る事、入れ替えの相手の選び方。
"""
from __future__ import annotations

from collections import Counter

import i49zzzzz_task_reference as R
import i49zzzzz_writer_reference as W

NOUNS = ("NOUN", "PROPN")
PRED = ("VERB", "ADJ")
KINDS = ("片方だけ", "両方", "どちらも無し", "観測不足")
MIN_RAWS = (1, 2)


def links(toks):
    """外の文の語の並び [(番号, 語, 見出し語, UPOS, 係る先, 係り方)] → [(名詞の見出し語, 述語の見出し語)]。"""
    by = {t[0]: t for t in toks}
    out = []
    for t in toks:
        h = by.get(t[4])
        if h is None or h[0] == t[0]:
            continue
        if t[3] in NOUNS and h[3] in PRED:
            out.append((t[2], h[2]))
        elif t[3] in PRED and t[5].startswith("acl") and h[3] in NOUNS:
            out.append((h[2], t[2]))
    return out


def count(sents, preds):
    """sents = 語の並びを順に出す物。preds = 組をためる述語（会話の返事に出た物だけ。数えを小さく保つ）。→ dict(名, 述, 組, 全, 文)。"""
    preds = set(preds)
    n, v, p, tot, ns = Counter(), Counter(), Counter(), 0, 0
    for toks in sents:
        ns += 1
        for a, b in links(toks):
            n[a] += 1
            v[b] += 1
            tot += 1
            if b in preds:
                p[(a, b)] += 1
    return dict(名=n, 述=v, 組=p, 全=tot, 文=ns)


def partners(cnt, nouns):
    """名詞 → 外の文での出る数が一番近い、別の名詞（nouns に無い物。同じ相手は二度使わない）。出ない名詞には相手を付けない。"""
    order = sorted(cnt["名"], key=lambda w: (-cnt["名"][w], w))
    pos = {w: i for i, w in enumerate(order)}
    used, out = set(nouns), {}
    for w in sorted(nouns, key=lambda w: (-cnt["名"].get(w, 0), w)):
        if w not in pos:
            continue
        for d in range(1, len(order)):
            for j in (pos[w] + d, pos[w] - d):
                if 0 <= j < len(order) and order[j] not in used:
                    out[w] = order[j]
                    used.add(order[j])
                    break
            if w in out:
                break
    return out


def parts(row):
    """→ ({候補: その候補だけの名前の名詞}, 返事の述語, 返事の名詞の数)。"""
    cl, fin = W.clusters(row)
    cands = row["候補"]
    name = {c: {w for w, p in cl[c]["名前"] if p in NOUNS} for c in cands}
    mine = {c: sorted(name[c] - set().union(*[name[x] for x in cands if x != c] or [set()])) for c in cands}
    return mine, sorted({w for w, p in fin if p in PRED}), len({w for w, p in fin if p in NOUNS})


def ratio(cnt, n, v):
    raw = cnt["組"].get((n, v), 0)
    exp = cnt["名"].get(n, 0) * cnt["述"].get(v, 0) / cnt["全"] if cnt["全"] else 0.0
    return raw, (raw / exp if exp > 0 else 0.0)


def judge(row, cnt, min_raw=1, swap=None):
    """→ dict(種類, 対象, 根拠の有る候補, 組=[(生, 比 > 1 か)], 述語が無い)。swap = 名詞の入れ替えの表（対照）。"""
    mine, preds, n_fin_nouns = parts(row)
    if swap is not None:
        mine = {c: [swap[w] for w in ws if w in swap] for c, ws in mine.items()}
    seen_p = [v for v in preds if cnt["述"].get(v, 0) > 0]
    seen_n = {c: [w for w in ws if cnt["名"].get(w, 0) > 0] for c, ws in mine.items()}
    pairs, has = [], []
    for c in row["候補"]:
        ok = False
        for w in seen_n[c]:
            for v in seen_p:
                raw, rt = ratio(cnt, w, v)
                pairs.append((raw, rt > 1.0))
                ok = ok or (raw >= min_raw and rt > 1.0)
        if ok:
            has.append(c)
    if not seen_p or any(not ws for ws in seen_n.values()):
        kind = "観測不足"
    else:
        kind = "片方だけ" if len(has) == 1 else ("両方" if len(has) > 1 else "どちらも無し")
    return dict(種類=kind, 対象=has[0] if kind == "片方だけ" else R.UNDECIDABLE, 根拠の有る候補=has, 組=pairs, 述語が無い=not preds, 名詞だけ=(not preds and n_fin_nouns > 0))


def name_of(min_raw):
    return f"係り受け・生の件数 {min_raw} 以上"


def targets(evals, cnt):
    """→ ({読み方: {ID: 対象}}, {読み方: {ID: judge の結果}}, 候補の名詞, 入れ替えの表, 主の板の対象)。"""
    nouns = sorted({w for r in evals for ws in parts(r)[0].values() for w in ws})
    swp = partners(cnt, nouns)
    newest = {r["ID"]: W.board_pick(r, **W.BOARDS[W.BOARD])[0] for r in evals}
    base = {r["ID"]: W.board_pick(r, **W.BOARDS[W.BOARD_HOLD])[0] for r in evals}
    got, diag = {}, {}
    for mr in MIN_RAWS:
        m = name_of(mr)
        j = {r["ID"]: judge(r, cnt, mr) for r in evals}
        js = {r["ID"]: judge(r, cnt, mr, swp) for r in evals}
        diag[m] = j
        got[m] = {i: x["対象"] for i, x in j.items()}
        got[m + "・名詞を入れ替えた対照"] = {i: x["対象"] for i, x in js.items()}
        got[m + "・同じ会話でだけ答える比べ役"] = {i: (newest[i] if x["対象"] not in R.HOLDS else R.UNDECIDABLE) for i, x in j.items()}
        got[m + "・主の板が保留した時だけ"] = {i: (base[i] if base[i] not in R.HOLDS else x["対象"]) for i, x in j.items()}
    return got, diag, nouns, swp, base


def measure(evals, cnt):
    """evals = W.measure と同じ形（群・正解対象は採点にだけ使う）。→ 数だけ。"""
    gs = []
    for r in evals:
        if r["群"] not in gs:
            gs.append(r["群"])
    gs.sort(key=lambda g: g == "不明")
    got, diag, nouns, swp, base = targets(evals, cnt)
    solv = [r for r in evals if r["正解対象"] != R.UNDECIDABLE]
    unk = [r for r in evals if r["正解対象"] == R.UNDECIDABLE]
    out = dict(読み方ごと={}, 診断={}, 主の板からの動き={})
    for m, tg in got.items():
        e = {}
        for g in gs:
            rs = [r for r in evals if r["群"] == g]
            xs = [tg[r["ID"]] for r in rs]
            e[g] = {"会話": len(rs), "当たり": sum(x == r["正解対象"] or (x in R.HOLDS and r["正解対象"] == R.UNDECIDABLE) for x, r in zip(xs, rs)),
                    "誤対象": sum(x not in R.HOLDS and x != r["正解対象"] for x, r in zip(xs, rs)), "保留": sum(x in R.HOLDS for x in xs)}
        ans = [r for r in solv if tg[r["ID"]] not in R.HOLDS]
        e["対"] = {"解ける会話で答えた": f"{len(ans)} / {len(solv)}", "答えた内の当たり": f"{sum(tg[r['ID']] == r['正解対象'] for r in ans)} / {len(ans)}",
                   "解ける会話の当たり": f"{sum(tg[r['ID']] == r['正解対象'] for r in solv)} / {len(solv)}",
                   "不明で対象を返した": f"{sum(tg[r['ID']] not in R.HOLDS for r in unk)} / {len(unk)}"}
        out["読み方ごと"][m] = e
        if m.endswith("主の板が保留した時だけ"):
            mv = Counter()
            for r in evals:
                b0, b1, g = base[r["ID"]], tg[r["ID"]], r["正解対象"]
                if b0 != b1:
                    kind = "不明" if g == R.UNDECIDABLE else "過剰保留"
                    mv[f"{kind} → {'当たり' if b1 == g else '誤対象'}"] += 1
            out["主の板からの動き"][m] = dict(sorted(mv.items()))
    for mr in MIN_RAWS:
        m = name_of(mr)
        d = {}
        for g in gs:
            rs = [r for r in evals if r["群"] == g]
            c = Counter(diag[m][r["ID"]]["種類"] for r in rs)
            e = {k: c.get(k, 0) for k in KINDS}
            e["片方だけの内、正解の側"] = sum(diag[m][r["ID"]]["種類"] == "片方だけ" and diag[m][r["ID"]]["対象"] == r["正解対象"] for r in rs)
            e["両方の内、正解の側にも根拠"] = sum(diag[m][r["ID"]]["種類"] == "両方" and r["正解対象"] in diag[m][r["ID"]]["根拠の有る候補"] for r in rs)
            d[g] = e
        out["診断"][m] = d
    j = diag[name_of(MIN_RAWS[0])]
    ps = [p for x in j.values() for p in x["組"]]
    out["分母"] = {"会話": len(evals), "係り受けを測れた会話（観測不足でない）": sum(x["種類"] != "観測不足" for x in j.values()),
                 "返事に述語が無い会話": sum(x["述語が無い"] for x in j.values()), "その内、返事が名詞だけの会話": sum(x["名詞だけ"] for x in j.values()),
                 "候補の名詞": len(nouns), "外の文に出る候補の名詞": sum(cnt["名"].get(w, 0) > 0 for w in nouns), "入れ替えの相手が付いた名詞": len(swp),
                 "比べた組": len(ps), "生の件数が 1 以上の組": sum(a >= 1 for a, _ in ps), "生の件数が 2 以上の組": sum(a >= 2 for a, _ in ps),
                 "比が 1 を超えた組": sum(b for _, b in ps), "生の件数の合計": sum(a for a, _ in ps)}
    out["外の文"] = {"文": cnt["文"], "組の合計": cnt["全"], "名詞の種類": len(cnt["名"]), "述語の種類": len(cnt["述"])}
    return out


def pair_score(evals, got):
    """対の検証（run151）。evals の行は 対（場面の番号）と 版（A / B / 両方）を持つ。同じ対の 3 つの版は、最後の一言だけが違う。
    got = {読み方: {ID: 対象}}。→ {読み方: 数}。主の数 = A 版と B 版の両方で正解した対の数。"""
    pairs = sorted({r["対"] for r in evals})
    by = {(r["対"], r["版"]): r for r in evals}
    out = {}
    for m, tg in got.items():
        def ok(k, v):
            r = by[(k, v)]
            return tg[r["ID"]] == r["正解対象"]
        def held(k, v):
            return tg[by[(k, v)]["ID"]] in R.HOLDS
        ab = [(k, v) for k in pairs for v in ("A", "B")]
        out[m] = {"両方の版で正解した対": f"{sum(ok(k, 'A') and ok(k, 'B') for k in pairs)} / {len(pairs)}",
                  "片方の版だけ正解した対": sum(ok(k, "A") != ok(k, "B") for k in pairs),
                  "A 版と B 版で同じ答えを返した対": sum(tg[by[(k, 'A')]["ID"]] == tg[by[(k, 'B')]["ID"]] for k in pairs),
                  "その内、どちらも保留": sum(held(k, "A") and held(k, "B") for k in pairs),
                  "3 つの版で全部同じ答えの対": sum(len({tg[by[(k, v)]["ID"]] for v in ("A", "B", "両方")}) == 1 for k in pairs),
                  "A 版・B 版の会話": {"当たり": sum(ok(*x) for x in ab), "誤対象": sum(not ok(*x) and not held(*x) for x in ab), "保留": sum(held(*x) for x in ab), "会話": len(ab)},
                  "どちらにも合う版で保留できた": f"{sum(held(k, '両方') for k in pairs)} / {len(pairs)}"}
    return out
