"""I49zzzzz 段 2: 別の書き手の会話で、相づち・割り込みを挟んでも対象を受け渡せるか（run149。研究担当の案と場面の指定 = 掲示板 #85。未確定の試し）。

会話は、場面の指定（カード）と依頼文だけを渡した別の書き手（新しく立てた Claude の下請け 3 つ、10 枚ずつ）が書いた創作。人同士の会話ではない。
群: 間に入る発話（相づち / 割り込み）× 最後に名前が出る作業と最終返答の対象が 一致 / 不一致、各 6。加えて対応の決まらない 6（不明）。
状態の読み（Table）は run147 のまま、受け渡しの決め方は run148 のまま（i49zzzzz_task_reference）。ここでは学び直さず、決め方も替えない。

2 つの試験:
  対象を当てる（照会対象は渡さない）: 最終発話が、2 つの作業（候補 = カードの作業A・作業B の名前。入力として渡す）のどちらの話かを返す。
    直近名               履歴の全部（最後の発話も含む）で、一番後に名前が出た候補。配線の確かめ: 一致群で全部、不一致群で 0 に成るはず。
    直前の対象・新しい方 run148 の決め方を最終発話に当てた物。最終発話に候補の名前が有れば、その中で一番後の物。無ければ、最終発話より前の、
                         尋ねる側（1 番目の話し手）の一番近い発話で、一番後に名前が出た候補。最終発話が尋ねる側の物なら、引き継がない（手掛かり無し）。
    直前の対象・一つだけ 同じく、ただし尋ねる側の発話に候補が 1 つだけの時に限る。2 つなら特定不能。
    正解 = カードの最終返答の対象（不明は特定不能）。
  状態を読む（照会対象を渡す。従来の形）: run148 の 4 つ（今の方式・答えの中だけ・新しい方・一つだけ）と、
    対象を渡して最終発話を読む  正しい対象が最終発話の話だと外から渡し、最終発話の語の全部を Table で読む（言い換えの読みだけを測る）。
    正解 = カードの最終返答が伝える状態（不明は特定不能。照会対象は作業A）。根拠にした発話の番号も記す（最終発話か、それより前か）。
保留 = 手掛かり無し・同点・特定不能。不明では「保留できた」、解ける 24 では「誤って保留」として対にして記す。
run150 で足した読み方（run149 の 30 会話で形を見て決めた。run149 の数は開発扱い）:
  開いている問いの板               board_run の頭に書いた。決め手が無い時は、一番新しい開いた問いを取る。
  板・決め手が無ければ保留         同じ板で、残った問いの指す候補が 1 つに決まらない時は特定不能（こちらを主とする）。
  板・「？」を見ない               比べ役。「？」を使わず、名前の出た区間を全部問いとして開く（決め手が無ければ保留）。
  板で対象を決めて最終発話を読む   「板・決め手が無ければ保留」の対象が照会対象と同じなら、最終発話の語の全部を Table で読む。違えば手掛かり無し、板が保留なら保留。
発話の切り方（書き手ごとに形が違うため）: 「／」か「/」（前後の空白を含む）で切り、各片の頭の「印：」（全角か半角のコロン、印は 12 字まで）を話し手とする。
印の無い片は前の発話に繋ぐ。
乱数は使わない。手で置いた物: 発話の切り方、尋ねる側 = 1 番目の話し手、保留の扱い、run147・run148 から引き継いだ物。
"""
from __future__ import annotations

import re
from collections import Counter

import i49zzzz_target_verb as T
import i49zzzzz_task_reference as R

CUT = re.compile(r"\s*[／/]\s*")
WHO = re.compile(r"^([^：:「」]{1,12})[：:]\s*(.*)$", re.S)
BOARD = "開いている問いの板"
BOARD_HOLD = "板・決め手が無ければ保留"
BOARD_NOQ = "板・「？」を見ない"
BOARDS = {BOARD: dict(use_q=True, tie="新しい方"), BOARD_HOLD: dict(use_q=True, tie="保留"), BOARD_NOQ: dict(use_q=False, tie="保留")}
BOARD_STATE = "板で対象を決めて最終発話を読む"
TARGET_METHODS = ("直近名", "直前の対象・新しい方", "直前の対象・一つだけ", BOARD, BOARD_HOLD, BOARD_NOQ, "手触り・名前の語", "手触り・名前と近くの語", "板と手触り")
STATE_METHODS = ("今の方式", "答えの中だけ", "直前の対象・新しい方", "直前の対象・一つだけ", "対象を渡して最終発話を読む", BOARD_STATE)
NULL = "確かめの世界"


def utterances(history):
    """→ [(印, 中身)]。"""
    out = []
    for piece in CUT.split(history.strip()):
        if not piece:
            continue
        m = WHO.match(piece)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
        elif out:
            out[-1] = (out[-1][0], out[-1][1] + "／" + piece)
        else:
            out.append(("", piece))
    return out


SEG = re.compile(r"[^。！？!?]*[。！？!?]+|[^。！？!?]+$")


def segments(text):
    """句点・疑問符・感嘆符で切った区間（終わりの記号を付けたまま）。"""
    return [g.strip() for g in SEG.findall(text) if g.strip()]


def last_name(text, cands):
    hits = {c: text.rfind(c) for c in cands if c in text}
    return max(hits, key=lambda c: (hits[c], len(c))) if hits else None


def asked(text, toks, cands):
    """発話の区間ごとに、(問われている候補の並び, 区間が「？」で終わるか)。候補が出ない区間は入れない。
    区間に候補が 2 つ出る時は、掛かり方を辿って「区間の終わりの語と同じ節」に居る候補だけを残す（1 つも残らなければ、両方）。"""
    flat = "".join(text.split())
    spans, k = [], 0
    for t in toks:
        w = "".join(t[5].split())
        spans.append((k, k + len(w)))
        k += len(w)
    aligned = "".join("".join(t[5].split()) for t in toks) == flat
    out, at = [], 0
    for g in segments(flat):
        a = flat.find(g, at)
        b = a + len(g)
        at = b
        names = [c for c in cands if c in g]
        if not names:
            continue
        if len(names) > 1 and aligned:
            seg = [t for t, (x, y) in zip(toks, spans) if x < b and y > a]
            body = [t for t in seg if t[2] not in T.SKIP]
            root = T.clause_head(toks, body[-1]) if body else None
            keep = []
            for c in names:
                tt = T.target_tokens(seg, c)
                if not tt:
                    continue
                sr = T.span_root(toks, tt)
                by = {x[0]: x for x in toks}
                h = T.clause_head(toks, sr) if not T.is_head(sr) else T.clause_head(toks, by.get(sr[3], sr))
                if h is root:
                    keep.append(c)
            if keep:
                names = keep
        out.append((sorted(names, key=g.find), g[-1:] in "？?"))
    return out


def board_run(row, use_q=True, tie="新しい方"):
    """開いている問いの板（run149 の 30 会話で形を見て決めた = 開発。run150 で、呼び掛け・宛先と、決め手が無い時の扱いを足した）。
    発話を順に読み、「？」で終わる区間で候補が問われたら、(尋ねた話し手, 候補) の問いを板に開く。
    尋ねた話し手ではない話し手が、「？」の無い区間でその候補の名前を言ったら、その問いは閉じる。相づちや名前の無い発話では閉じない。
    最終発話は、最終発話の話し手が尋ねた物ではない、開いている問い（= 残り）の内のどれかへの答えとする。残りの選び方:
      1. 最終発話の中に他の話し手の印（2 字以上）が出て、その話し手が尋ねた問いが残りに有れば、それだけに絞る（呼び掛け）。
      2. 問いの発話の中に最終発話の話し手の印（2 字以上）が出る問いが残りに有れば、それだけに絞る（宛先）。
      3. 絞った後の問いが指す候補が 1 つに決まれば、それ。決まらない時は、tie = 新しい方 なら一番新しい問い、tie = 保留 なら特定不能。
      選んだ問いの候補が 2 つなら特定不能。
    「？」の問いが会話に 1 つも無い時だけ、名前の出た区間（「？」無し）を問いの代わりにする。use_q = False の時は「？」を見ず、名前の出た区間を全部問いとして開く（閉じない）。
    → dict(対象=対象 / 保留の印, k=問いの発話の番号 か None, 開いた=[問い], 残り=[問い], 絞り=無し / 呼び掛け / 宛先)。"""
    us, cands = row["発話"], row["候補"]
    n = len(us)
    fin_who, fin_text = us[-1][0], us[-1][1]
    name = last_name(fin_text, cands)
    if name:
        return dict(対象=name, k=n, 開いた=[], 残り=[], 絞り="最終発話の名前")
    opened, mentions, any_q = [], [], False
    for k, (who, text, toks) in enumerate(us[:-1], 1):
        for names, is_q in asked(text, toks, cands):
            if is_q or not use_q:
                any_q = True
                opened.append(dict(誰=who, 候補=names, k=k, 閉=False, 文=text))
            else:
                mentions.append(dict(誰=who, 候補=names, k=k, 閉=False, 文=text))
                for q in opened:
                    if q["誰"] != who and not q["閉"] and set(q["候補"]) <= set(names):
                        q["閉"] = True
    base = opened if any_q else mentions
    pool = [q for q in base if not q["閉"] and q["誰"] != fin_who]
    out = dict(開いた=base, 残り=pool, 絞り="無し")
    if not pool:
        return dict(out, 対象=T.NO_CLUE, k=None)
    labels = {w for w, _, _ in us if len(w) > 1}
    called = [q for q in pool if q["誰"] in labels and q["誰"] != fin_who and q["誰"] in fin_text]
    if called and len(called) < len(pool):
        pool, out["絞り"] = called, "呼び掛け"
    else:
        to_me = [q for q in pool if fin_who in labels and fin_who in q["文"]]
        if to_me and len(to_me) < len(pool):
            pool, out["絞り"] = to_me, "宛先"
    kinds = {tuple(q["候補"]) for q in pool}
    if len(kinds) > 1 and tie == "保留":
        return dict(out, 対象=R.UNDECIDABLE, k=None)
    q = pool[-1]
    return dict(out, 対象=q["候補"][0], k=q["k"]) if len(q["候補"]) == 1 else dict(out, 対象=R.UNDECIDABLE, k=None)


def board_pick(row, use_q=True, tie="新しい方"):
    b = board_run(row, use_q, tie)
    return b["対象"], b["k"]


def board_miss(row, b):
    """外れの分け（採点だけ。正解対象を使う）。→ 当たり / 過剰保留 / 保留できた / 開き損ね / 早く閉じた / 自分の問いにした / 別の問いを選んだ / 不明で対象を返した。"""
    g, got = row["正解対象"], b["対象"]
    if g == R.UNDECIDABLE:
        return "保留できた" if got in R.HOLDS else "不明で対象を返した"
    if got == g:
        return "当たり"
    if got in R.HOLDS and any(g in q["候補"] for q in b["残り"]):
        return "過剰保留"
    mine = [q for q in b["開いた"] if g in q["候補"]]
    if not mine:
        return "開き損ね"
    if all(q["閉"] for q in mine):
        return "早く閉じた"
    if not any(g in q["候補"] for q in b["残り"]):
        return "自分の問いにした"
    return "別の問いを選んだ"


CONTENT = ("NOUN", "PROPN", "VERB", "ADJ", "ADV")


def clusters(row):
    """最終発話より前の発話から、候補ごとの語の集まり。→ ({候補: dict(名前={(見出し語, 品詞)}, 近く={…})}, 最終発話の内容語の並び)。
    名前 = 候補の名前を作る内容語。近く = その候補だけが出る区間の内容語（名前の語は除く）。2 つの候補が並ぶ区間の語は、どちらにも入れない。"""
    us, cands = row["発話"], row["候補"]
    fin = [(t[1], t[2]) for t in us[-1][2] if t[2] in CONTENT]
    out = {c: dict(名前=set(), 近く=set()) for c in cands}
    for who, text, toks in us[:-1]:
        flat = "".join(text.split())
        spans, k = [], 0
        for t in toks:
            w = "".join(t[5].split())
            spans.append((k, k + len(w)))
            k += len(w)
        at = 0
        for g in segments(flat):
            a = flat.find(g, at)
            b = a + len(g)
            at = b
            seg = [t for t, (x, y) in zip(toks, spans) if x < b and y > a]
            inside = [c for c in cands if c in g]
            for c in inside:
                tt = T.target_tokens(seg, c)
                out[c]["名前"] |= {(t[1], t[2]) for t in tt if t[2] in CONTENT}
                if len(inside) == 1:
                    ids = {t[0] for t in tt}
                    out[c]["近く"] |= {(t[1], t[2]) for t in seg if t[2] in CONTENT and t[0] not in ids}
    return out, fin


def touch_scores(row):
    """手触りの語（run149・run150 の会話を開発用に使う下調べ）。最終発話の語と、候補ごとの語の重なり。→ {候補: (名前の点, 近くの点)}。
    名前の点 = 候補の名前を作る語の見出し語が最終発話に出る数 + 候補の名前の 2 字の並びが最終発話の文字に出る数。
    近くの点 = 最終発話より前で、その候補だけが出る区間の内容語の内、もう一方の候補の区間には出ず、最終発話に出る語の数。"""
    cl, fin = clusters(row)
    cands, fin_text = row["候補"], row["発話"][-1][1]
    F = {w for w, _ in fin}
    name = {c: {w for w, _ in cl[c]["名前"]} for c in cands}
    near = {c: {w for w, _ in cl[c]["近く"]} for c in cands}
    out = {}
    for c in cands:
        o = [x for x in cands if x != c]
        other_near = set().union(*(near[x] for x in o)) if o else set()
        other_name = set().union(*(name[x] for x in o)) if o else set()
        grams = {c[i:i + 2] for i in range(len(c) - 1)}
        out[c] = (len(F & (name[c] - other_name)) + sum(g in fin_text for g in grams), len(F & (near[c] - other_near - name[c])))
    return out


def touch_kind(row):
    """手触りの手掛かりが、片方だけ / 両方 / どちらにも無し（名前と近くの語を合わせた点で）。"""
    sc = [a + b for a, b in touch_scores(row).values()]
    n = sum(x > 0 for x in sc)
    return "片方だけ" if n == 1 else ("両方" if n > 1 else "どちらにも無し")


def attr_scores(row, voc):
    """語板の属性の近さ（研究担当の案 (ii) = #96）。候補ごとに、最終発話の内容語それぞれについて「その候補の語（名前と近くの語）の内で一番近い物の近さ」を取り、平均する。
    両方の候補の集まりに有る語は、どちらからも外す。最終発話の語の内、候補の名前の語と同じ物は外す。
    → ({候補: 点 か None}, dict(最終発話の語, 板に有る最終発話の語, 候補の語, 板に有る候補の語))。voc = i49zzzv_word_gate.Vocab（swap=True なら入れ替えの対照）。"""
    cl, fin = clusters(row)
    cands = row["候補"]
    words = {c: cl[c]["名前"] | cl[c]["近く"] for c in cands}
    both = set.intersection(*words.values()) if len(cands) > 1 else set()
    names = set().union(*(cl[c]["名前"] for c in cands))
    fin = [w for w in dict.fromkeys(fin) if w not in names]
    fin_in = [w for w in fin if w in voc.ix]
    out, n_all, n_in = {}, 0, 0
    for c in cands:
        mine = [w for w in sorted(words[c] - both)]
        have = [w for w in mine if w in voc.ix]
        n_all += len(mine)
        n_in += len(have)
        if not fin_in or not have:
            out[c] = None
            continue
        idx = [voc.ix[w] for w in have]
        out[c] = float(sum(max(float(voc.near(w)[i]) for i in idx) for w in fin_in) / len(fin_in))
    return out, dict(最終発話の語=len(fin), 板に有る最終発話の語=len(fin_in), 候補の語=n_all, 板に有る候補の語=n_in)


def attr_pick(row, voc, pool=None):
    """→ 対象 / 手掛かり無し / 同点。pool を渡すと、その候補の中だけで比べる。"""
    sc, _ = attr_scores(row, voc)
    sc = {c: v for c, v in sc.items() if v is not None and (pool is None or c in pool)}
    if len(sc) < 2:
        return T.NO_CLUE
    top = max(sc.values())
    best = [c for c in sc if abs(sc[c] - top) < 1e-9]
    return best[0] if len(best) == 1 else T.TIE


def touch_pick(row, use_near):
    sc = {c: (a + (b if use_near else 0)) for c, (a, b) in touch_scores(row).items()}
    top = max(sc.values()) if sc else 0
    best = [c for c in sc if sc[c] == top]
    return (best[0], None) if top > 0 and len(best) == 1 else (T.NO_CLUE, None)


TOUCH = {"手触り・名前の語": False, "手触り・名前と近くの語": True}
MIX = "板と手触り"


def pick_target(row, method):
    """→ (対象 / 保留の印, 名前を拾った発話の番号 か None)。"""
    us, cands = row["発話"], row["候補"]
    if method in BOARDS:
        return board_pick(row, **BOARDS[method])
    if method in TOUCH:
        return touch_pick(row, TOUCH[method])
    if method == MIX:                                              # 手触りで 1 つに決まればそれ、決まらなければ板（決め手が無ければ保留）
        t = touch_pick(row, True)
        return t if t[0] not in R.HOLDS else board_pick(row, **BOARDS[BOARD_HOLD])
    if method == "直近名":
        best = None
        for k, (_, text, *_r) in enumerate(us, 1):
            for c in cands:
                p = text.rfind(c)
                if p >= 0 and (best is None or (k, p) >= (best[1], best[2])):
                    best = (c, k, p)
        return (best[0], best[1]) if best else (T.NO_CLUE, None)
    n = len(us)
    fin = us[-1][1]
    name = last_name(fin, cands)
    if name:
        return name, n
    asker = us[0][0]
    if us[-1][0] == asker:
        return T.NO_CLUE, None
    for k in range(n - 1, 0, -1):
        if us[k - 1][0] == asker:
            h = R.hold_target(us[k - 1][1], cands, "新しい方" if method.endswith("新しい方") else "一つだけ")
            if h is None:
                return T.NO_CLUE, None
            return h, (None if h == R.UNDECIDABLE else k)
    return T.NO_CLUE, None


ATTR_METHODS = ("属性の近さ", "属性の近さ・入れ替えの対照", "板で残った問いを属性で選ぶ", "同・入れ替えの対照", "手触りが無い時だけ属性")


def attr_targets(r, voc, swp):
    """語板を使う読み方の、対象（run151 の下調べ）。"""
    b = board_run(r, **BOARDS[BOARD_HOLD])
    pool = sorted({c for q_ in b["残り"] for c in q_["候補"]})

    def after_board(v):
        if b["対象"] != R.UNDECIDABLE or len(pool) < 2:
            return b["対象"]
        got = attr_pick(r, v, pool)
        return got if got not in R.HOLDS else R.UNDECIDABLE
    t = touch_pick(r, True)[0]
    return {"属性の近さ": attr_pick(r, voc), "属性の近さ・入れ替えの対照": attr_pick(r, swp), "板で残った問いを属性で選ぶ": after_board(voc), "同・入れ替えの対照": after_board(swp),
            "手触りが無い時だけ属性": t if t not in R.HOLDS else attr_pick(r, voc)}


def measure_attr(evals, voc, swp):
    """→ dict(読み方ごと={群: 当たり・誤対象・保留}, 対, 手触りの診断, 語板に有る割合, 主の板からの動き)。数だけ。"""
    gs = []
    for r in evals:
        if r["群"] not in gs:
            gs.append(r["群"])
    gs.sort(key=lambda g: g == "不明")
    got = {r["ID"]: attr_targets(r, voc, swp) for r in evals}
    base = {r["ID"]: board_pick(r, **BOARDS[BOARD_HOLD])[0] for r in evals}
    out = dict(読み方ごと={}, 手触りの診断={}, 主の板からの動き={})
    solv = [r for r in evals if r["正解対象"] != R.UNDECIDABLE]
    unk = [r for r in evals if r["正解対象"] == R.UNDECIDABLE]
    for m in ATTR_METHODS:
        e = {}
        for g in gs:
            rs = [r for r in evals if r["群"] == g]
            xs = [got[r["ID"]][m] for r in rs]
            e[g] = {"会話": len(rs), "当たり": sum(x == r["正解対象"] or (x in R.HOLDS and r["正解対象"] == R.UNDECIDABLE) for x, r in zip(xs, rs)),
                    "誤対象": sum(x not in R.HOLDS and x != r["正解対象"] for x, r in zip(xs, rs)), "保留": sum(x in R.HOLDS for x in xs)}
        e["対"] = {"解ける会話の当たり": f"{sum(got[r['ID']][m] == r['正解対象'] for r in solv)} / {len(solv)}",
                   "解ける会話で誤って保留": f"{sum(got[r['ID']][m] in R.HOLDS for r in solv)} / {len(solv)}",
                   "不明で保留できた": f"{sum(got[r['ID']][m] in R.HOLDS for r in unk)} / {len(unk)}"}
        out["読み方ごと"][m] = e
        if m in ("板で残った問いを属性で選ぶ", "同・入れ替えの対照"):
            mv = Counter()
            for r in evals:
                b0, b1, g = base[r["ID"]], got[r["ID"]][m], r["正解対象"]
                if b0 == b1:
                    continue
                kind = "不明" if g == R.UNDECIDABLE else ("過剰保留" if b0 in R.HOLDS else "誤対象")
                mv[f"{kind} → {'当たり' if b1 == g else ('保留' if b1 in R.HOLDS else '誤対象')}"] += 1
            out["主の板からの動き"][m] = dict(sorted(mv.items()))
    for g in gs:
        rs = [r for r in evals if r["群"] == g]
        d = Counter(touch_kind(r) for r in rs)
        one = [r for r in rs if touch_kind(r) == "片方だけ"]
        d["片方だけの内、正解の側"] = sum(touch_pick(r, True)[0] == r["正解対象"] for r in one)
        out["手触りの診断"][g] = dict(sorted(d.items()))
    cov = Counter()
    for r in evals:
        for k, v in attr_scores(r, voc)[1].items():
            cov[k] += v
    out["語板に有る割合"] = dict(cov)
    out["属性で比べられた会話"] = sum(all(v is not None for v in attr_scores(r, voc)[0].values()) for r in evals)
    return out


def measure(train, evals):
    """train = [dict(状態, 言い方の語)]（run147 の学び）。
    evals = [dict(ID, 群, 候補, 照会対象, 正解対象, 正解状態, 履歴の語, 発話=[(印, 中身, 語)])]。群・正解は採点にだけ使う。→ 数だけ。"""
    ex = [(T.feats(r["言い方の語"]), r["状態"]) for r in train]
    tab = T.Table(ex)
    null = T.Table([(f, y) for (f, _), y in zip(ex, T.golden_labels([y for _, y in ex]))])
    rows = []
    for r in evals:
        n = len(r["発話"])
        rr = dict(r, 対象たち=r["候補"])
        tgt = {m: pick_target(r, m) for m in TARGET_METHODS}
        whole = T.extract(r["履歴の語"], r["照会対象"])
        reads = {"今の方式": (tab.read(T.feats(whole["言い方"]))[0] if whole["述語に着いた"] else T.NO_CLUE, None)}
        for m, mode in (("答えの中だけ", None), ("直前の対象・新しい方", "新しい方"), ("直前の対象・一つだけ", "一つだけ")):
            a = R.answer_reads(rr, mode)
            reads[m] = (R.read_with(tab, a)[0], a["使った発話"])
        reads["対象を渡して最終発話を読む"] = (tab.read(T.feats(r["発話"][-1][2]))[0], n)
        bt = tgt[BOARD_HOLD][0]
        reads[BOARD_STATE] = (tab.read(T.feats(r["発話"][-1][2]))[0], n) if bt == r["照会対象"] else ((bt if bt in R.HOLDS else T.NO_CLUE), None)
        a = R.answer_reads(rr, "新しい方")
        reads[NULL] = (R.read_with(null, a)[0], a["使った発話"])
        rows.append(dict(ID=r["ID"], 群=r["群"], 発話の数=n, 正解対象=r["正解対象"], 正解状態=r["正解状態"], 対象=tgt, 状態=reads,
                         一致した語=tab.read(T.feats(r["発話"][-1][2]))[1]))

    def where(k, n):
        return "無し" if k is None else ("最終発話" if k == n else f"{n - k} つ前")

    out = dict(学びの照会=len(train), 学びの語の種類=len(tab.c), 会話=len(rows), 発話の数=dict(sorted(Counter(x["発話の数"] for x in rows).items())),
               最終発話で学びの語と合った数=dict(sorted(Counter(x["一致した語"] for x in rows).items())), 対象を当てる={}, 状態を読む={})
    gs = []
    for r in evals:                                                # 群の並びは、表に出た順（不明は最後）
        if r["群"] not in gs:
            gs.append(r["群"])
    gs.sort(key=lambda g: g == "不明")
    for m in TARGET_METHODS:
        e = {}
        for g in gs:
            xs = [x for x in rows if x["群"] == g]
            got = [x["対象"][m][0] for x in xs]
            e[g] = {"会話": len(xs), "当たり": sum(a == x["正解対象"] for a, x in zip(got, xs)), "保留": dict(Counter(a for a in got if a in R.HOLDS)),
                    "名前を拾った発話": dict(sorted(Counter(where(x["対象"][m][1], x["発話の数"]) for x in xs).items()))}
        solv = [x for x in rows if x["正解対象"] != R.UNDECIDABLE]
        unk = [x for x in rows if x["正解対象"] == R.UNDECIDABLE]
        e["対"] = {"不明で保留できた": f"{sum(x['対象'][m][0] in R.HOLDS for x in unk)} / {len(unk)}",
                   "解ける会話で誤って保留": f"{sum(x['対象'][m][0] in R.HOLDS for x in solv)} / {len(solv)}"}
        if m in BOARDS:
            by = {r["ID"]: r for r in evals}
            kinds = {x["ID"]: board_miss(by[x["ID"]], board_run(by[x["ID"]], **BOARDS[m])) for x in rows}
            for g in gs:
                e[g]["外れの分け"] = dict(sorted(Counter(kinds[x["ID"]] for x in rows if x["群"] == g).items()))
                e[g]["絞り"] = dict(sorted(Counter(board_run(by[x["ID"]], **BOARDS[m])["絞り"] for x in rows if x["群"] == g).items()))
                e[g]["誤対象"] = sum(x["対象"][m][0] not in R.HOLDS and x["対象"][m][0] != x["正解対象"] for x in rows if x["群"] == g)
        out["対象を当てる"][m] = e
    for m in STATE_METHODS + (NULL,):
        e = {}
        for g in gs:
            xs = [x for x in rows if x["群"] == g]
            got = [x["状態"][m][0] for x in xs]
            e[g] = {"会話": len(xs), "当たり": sum(a == x["正解状態"] for a, x in zip(got, xs)), "保留": dict(Counter(a for a in got if a in R.HOLDS)),
                    "根拠にした発話": dict(sorted(Counter(where(x["状態"][m][1], x["発話の数"]) for x in xs).items())),
                    "読みの行き先": dict(sorted(Counter(f"{x['正解状態']} → {a}" for a, x in zip(got, xs)).items()))}
        solv = [x for x in rows if x["正解対象"] != R.UNDECIDABLE]
        unk = [x for x in rows if x["正解対象"] == R.UNDECIDABLE]
        e["対"] = {"不明で保留できた": f"{sum(x['状態'][m][0] in R.HOLDS for x in unk)} / {len(unk)}",
                   "解ける会話で誤って保留": f"{sum(x['状態'][m][0] in R.HOLDS for x in solv)} / {len(solv)}",
                   "解ける会話の当たり": f"{sum(x['状態'][m][0] == x['正解状態'] for x in solv)} / {len(solv)}"}
        out["状態を読む"][m] = e
    out["行ごと"] = [dict(ID=x["ID"], 群=x["群"], 正解状態=x["正解状態"], 対象の当たり={m: x["対象"][m][0] == x["正解対象"] for m in TARGET_METHODS},
                        対象の保留={m: x["対象"][m][0] in R.HOLDS for m in TARGET_METHODS},
                        状態の読み={m: x["状態"][m][0] for m in STATE_METHODS + (NULL,)}) for x in sorted(rows, key=lambda x: x["ID"])]
    return out
