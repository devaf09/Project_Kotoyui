"""物語と人の読みから、教えた例を作る（完成の道 8。docs/completion_track.md の 道 8）。

  python tools/kotoyui_loop2_learn.py make <束のフォルダ>… [--out examples/loop2/learned/lines.txt] [--kinds 報告,返事] [--no-acts]

ねらい: 測り終えた束には、書き手の読みが付いている（問いごとの「報告」= 場所ごとの、言っている人。答えの種類と場所）。これを使って、行の句と述語に札を付け、
  板の教えた例に足す。人が 1 行ずつ札を付けない。外れた行だけを選ばない（読めた行も読めなかった行も、同じ決まりで全部書き出す）。
近さ（句の中身の語の集まりと、名前の中身の語の集まり）= 同じ 3 / 片方がもう片方に全部含まれる 2 / 縮めた言い方（物だけ。R.akin、R.akin_text）1 / 無し 0。
報告の行（返事でない行。話者 S）: 句の札だけを教える。
  1. その行より後ろの、同じ日の問いを順に見る。人の読みの「報告」に S が居る問いを使う（S の場所 = P、問いの物 = T）。
  2. 行の名詞の句ごとに、T との近さと、P との近さを比べる。近い方の札を付ける（物 / 場所）。同じ近さ（1 以上）なら、物。
     どちらも 0 なら、次の問いを見る。どの問いでも 0 なら、他。
  3. P に当たる句が 1 つも無い行は、書き出さない（あいさつの行、場所を言わない行、別の言い方で場所を言った行）。
返事の行（聞き返しへの返事。話者 S。前の問いと、次の問いの人の読みを比べる。次の問いが無ければ、書き出さない）:
  句の札:
  1. 次の問いの報告に S が居る（S の場所 = P）: P に当たる句（近さ 2 以上）に 場所。P に当たる句が 1 つも無い行は、書き出さない。
  2. 次の問いの報告に S が居ない: この行は、場所を言い立てていない。どの句にも 場所 は付けない。
     ただし、同じ区切り（前の問いと次の問いの間）のほかの行が、S の前の場所の名を言っている時は、書き出さない（S の報告を消したのが、どちらの行か決まらない）。
  3. どちらでも: 問いの物に当たる句に 物。前の問いの報告に在って、次の問いの報告から消えた場所に当たる句は、その句から掛かる先をたどった語のどれかが打ち消されているか、
     次の文の根が打ち消されている時に、無い場所（「机を見たけど無かった」「壁、今見てきた。掛かってなかった」）。そうでなければ 他。ほかの句は 他。
  述語の札（行いが、人の読みから決まる時だけ。決まらない行は、句の札だけを教える行に成る）:
  4. 許される行い: S の報告が消えた（前に居て、次に居ない）→ 無かった か 取り下げ。S は前にも次にも居らず、この行が消えた場所の名を言っている → 無かった。
     区切り（前の問いと次の問いの間）がこの 1 行だけの時: 前後で人の読みが何も変わらない → 他。前の問いは答えが出ておらず、次の問いの答えが S の場所で、
     消えた場所が無い → 有った。ほかは、決まらない（2 行の区切りでは、どちらの行が答えを決めたかが、人の読みからは決まらない）。
  5. 教えた例だけの板で述語を読む。句の札と合わせた行い（R.act_of）が、許される行いに入っていれば、その読みのまま教える。入っていなければ、
     述語 1 つの札を替えて許される行いに成る替え方のうち、板の票の差（今の札の票 − 替えた札の票）がいちばん小さい物を取る。1 つ替えても成らなければ、句の札だけを教える。
どの行も、代名詞には札を付けない。句の札が付いた語には、述語の札を付けない。印の字（{ } [ ] ( ) など）を含む発話は、書き出さない。
  書き出す前に、印つきの行を教える道具の読み方で読み直し、付けた札と同じに読めた行だけを残す。
書き出す形: 教えた例と同じ（tools/kotoyui_loop2_teach.py）。行いの欄は、句の札だけを教える行は「句」、述語の札も教える行は その行い。
  行の前に、# で出どころ（束と物語の名、行の種類。5 で述語の札を替えた行には「替」）を書く。
問いの物は、教えた例だけで作った板で読む（問いの中の「どこ」でない名詞の句）。読めなければ、物の札は付けない。
  覚えた例を足した板は、使わない（覚えた例が、自分で自分を変えない為）。
手で置いた値: 上の近さの決め方。
限り（読み）: 書き手が、同じ場所を別の語で言った時（かばん／鞄）は、その句に 場所 を付けられない（行ごと書き出さないか、他 に成る）。
  5 で板の読みのまま教える札は、行いが合っているだけで、述語ごとの札まで確かめた物ではない。
乱数なし。
"""
from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, HERE)

import kotoyui_loop2_teach as TE  # noqa: E402
import kotoyui_report_reader as R  # noqa: E402
import kotoyui_story as S  # noqa: E402
import kotoyui_tally as TL  # noqa: E402

PHRASE_ONLY = TE.PHRASE_ONLY
MARK = {R.THING: "{%s}", R.PLACE: "[%s]", R.NOPLACE: "(%s)", R.DID: "〈%s〉", R.NONE_THERE: "《%s》", R.BACK: "【%s】"}
MARK_CHARS = set(R.MARKS) | {v[0] for v in R.MARKS.values()}
OUT = os.path.join(ROOT, "examples", "loop2", "learned", "lines.txt")
REPORT, REPLY = "報告", "返事"
ANSWER = "回答"


def place_key(reader, text, memo):
    """場所の名 → 中身の語の集まり（採点の道具と同じ決め方）。"""
    if text not in memo:
        ks = set()
        for ph in R.phrases(R.repair(reader.parse(text))):
            if ph["品詞"] != "PRON":
                ks |= set(ph["鍵"])
        memo[text] = sorted(ks or {R.fold(text)})
    return memo[text]


def near(a, b):
    """中身の語の集まりどうしの近さ: 同じ 3 / 片方がもう片方に全部含まれる 2 / 無し 0。"""
    if not a or not b:
        return 0
    return 3 if set(a) == set(b) else 2 if R.same(a, b) else 0


def near_thing(thing, ph):
    """句と、問いの物との近さ（縮めた言い方は 1）。"""
    if thing is None:
        return 0
    return near(thing["鍵"], ph["鍵"]) or int(R.akin(thing["鍵"], ph["鍵"]) or R.akin_text(thing["句"], ph["句"]))


def denied(shapes, k, ph):
    """句から掛かる先をたどった語のどれかが打ち消されているか、次の文の根が打ち消されているか。"""
    toks = shapes[k][0]
    kids = R._kids(toks)
    i, seen = ph["頭"], set()
    while i and i not in seen:
        seen.add(i)
        if R.negated(toks, kids, i):
            return True
        i = toks[i - 1][3]
    if k + 1 < len(shapes):
        nxt = shapes[k + 1][0]
        root = next((t for t in nxt if not t[3] or t[3] == t[0]), None)
        return root is not None and R.negated(nxt, R._kids(nxt), root[0])
    return False


def mentions(reader, text, key):
    """発話の中に、その場所の名（中身の語の集まり）に当たる句が在るか。"""
    return any(near(key, ph["鍵"]) for _, phs, _ in reader.shapes(text) for ph in phs if ph["品詞"] != "PRON")


def pred_labels(reader, shapes, marks, want, acts):
    """述語の札を決める（頭の説明の 5）。→ ([(文の番号, 語の番号, 札)], 札を替えたか)。許される行いに合わせられなければ None。"""
    cues = R.line_cues([toks for toks, _, _ in shapes])
    cand = []
    for k, (toks, _, _) in enumerate(shapes):
        for i in R.predicates(toks):
            lab, votes = TL.read(reader.boards["述語"], R.pred_feats(toks, i, marks[k], reader.role_board, cues))
            fixed = marks[k].get(i, R.OTHER) != R.OTHER             # 句の札が付いた語には、述語の札を付けない
            cand.append((k, i, R.OTHER if fixed else lab, votes, fixed))
    labs, moved = [c[2] for c in cand], False
    if R.act_of(labs, want) not in acts:
        best = None
        for j, (_, _, lab, votes, fixed) in enumerate(cand):
            for new in R.PRED_LABELS:
                if not fixed and new != lab and R.act_of(labs[:j] + [new] + labs[j + 1:], want) in acts:
                    cost = votes[lab] - votes[new]
                    if best is None or cost < best[0]:
                        best = (cost, j, new)
        if best is None:
            return None
        labs[best[1]], moved = best[2], True
    return [(c[0], c[1], lab) for c, lab in zip(cand, labs)], moved


def mark_line(reader, who, text, label_of, acts=None):
    """発話に印を付ける。label_of(文の番号, 句, 手がかり, 行の形) → 句の札。acts = 許される行いの並び（None なら、句の札だけを教える行）。
    → (行いの欄, 印つきの発話, 句の札の並び, 述語の札を替えたか)。付けられなければ None。"""
    if any(c in MARK_CHARS for c in text):
        return None
    shapes = reader.shapes(text)
    pos, at = 0, []
    for toks, _, _ in shapes:
        at.append({})
        for t in toks:
            k = text.find(t[5], pos)
            if k < 0:
                return None
            at[-1][t[0]] = (k, k + len(t[5]))
            pos = k + len(t[5])
    want, spans, marks = [], [], []
    for k, (toks, phs, feats) in enumerate(shapes):
        marks.append({})
        for ph, f in zip(phs, feats):
            lab = R.OTHER if ph["品詞"] == "PRON" else label_of(k, ph, f, shapes)
            want.append(lab)
            marks[-1][ph["頭"]] = lab
            if lab != R.OTHER:
                spans.append((at[k][min(ph["語"] or [ph["頭"]])][0], at[k][ph["頭"]][1], lab))
    found = pred_labels(reader, shapes, marks, want, acts) if acts else None
    for col, preds, moved in ([(None,) + found] if found else []) + [(PHRASE_ONLY, None, False)]:
        both = spans + [(at[k][i][0], at[k][i][1], lab) for k, i, lab in preds or [] if lab != R.OTHER]
        out, last, ok = "", 0, True
        for s, e, lab in sorted(both):
            if s < last:                                             # 印が重なった（解析の形が崩れた行）
                ok = False
                break
            out += text[last:s] + MARK[lab] % text[s:e]
            last = e
        if not ok:
            continue
        out += text[last:]
        back = TE.shape_row(reader, "%s%s%s%s" % (who, R.QUOTE_L, out, R.QUOTE_R))   # 教える道具の読み方で読み直して、同じ札に成るか
        if back["問題"] or [lab for _, _, lab in back["句"]] != want:
            continue
        if col is None:
            if list(back["述語"]) != preds:
                continue
            col = R.act_of([lab for _, _, lab in preds], want)
        return col, out, want, moved
    return None


def learn_report(reader, who, text, pairs):
    """報告の行。pairs = [(問いの物, S の場所の中身の語)]。→ (行いの欄, 印つきの発話, 述語の札を替えたか) か None。"""
    def label_of(k, ph, feats, shapes):
        for thing, place in pairs:
            nt, npl = near_thing(thing, ph), near(place, ph["鍵"])
            if nt or npl:
                return R.THING if nt >= npl else R.PLACE
        return R.OTHER
    got = mark_line(reader, who, text, label_of) if pairs else None
    return (got[0], got[1], False) if got and R.PLACE in got[2] else None


def learn_reply(reader, who, text, thing, place, gone, acts=None):
    """返事の行。place = 次の問いでの S の場所の中身の語（居なければ None）。gone = 消えた場所の中身の語の並び。acts = 許される行い（決まらなければ None）。
    → (行いの欄, 印つきの発話, 述語の札を替えたか) か None。"""
    def label_of(k, ph, feats, shapes):
        nt, npl = near_thing(thing, ph), near(place, ph["鍵"]) if place else 0
        if nt and nt >= npl:
            return R.THING
        if npl:
            return R.PLACE
        if any(near(g, ph["鍵"]) for g in gone) and denied(shapes, k, ph):
            return R.NOPLACE
        return R.OTHER
    got = mark_line(reader, who, text, label_of, acts)
    if got is None or (place and R.PLACE not in got[2]):
        return None
    return (got[0], got[1], got[3]) if got[2] or got[0] != PHRASE_ONLY else None


def reply_acts(single, before, after, s_before, s_after, gone, says_gone, same_answer):
    """返事の行の、許される行い（頭の説明の 4）。決まらなければ None。"""
    if before is None:
        return None
    if single and all(before.get(k) == after.get(k) for k in ("種類", "場所", "報告")):
        return (R.OTHER,)
    if s_after is None:
        if s_before is not None:
            return (R.GONE, R.TAKE_BACK)
        return (R.GONE,) if says_gone else None
    if single and not gone and before.get("種類") != ANSWER and after.get("種類") == ANSWER and same_answer:
        return (R.SAW,)
    return None


def learn_story(reader, story, gold, memo=None, kinds=(REPORT, REPLY), with_acts=True):
    """台本と人の読み → [(行の種類（述語の札を替えた行は「 替」が付く）, 行いの欄, 印つきの行（話者「…」）)]。"""
    memo = {} if memo is None else memo
    out = []

    def key(place):
        return place_key(reader, place, memo)

    def place_of(row, who):
        return next((p for p, ws in ((row or {}).get("報告") or {}).items() if who in ws), None)
    for d, day in enumerate(story["日"], 1):
        rows = {q["番"]: q for q in gold["問い"] if q["日"] == d}
        n, seq = 0, []                                               # seq = (行の種類 か None, 文, 前の問いの番)
        for st in day:
            if "問い" in st:
                n += 1
                seq.append((None, st["問い"], n))
            else:
                seq.append((REPLY if "返事" in st else REPORT, st.get("返事") or st.get("行"), n))
        for i, (kind, body, n) in enumerate(seq):
            if kind is None or kind not in kinds:
                continue
            who, text = R.split_line(body)
            if who is None:
                continue
            later = [(q, rows.get(m)) for k, q, m in seq[i + 1:] if k is None and rows.get(m) is not None]
            got = None
            if kind == REPORT:
                pairs = [(reader.read_question(q)["物"], key(place_of(row, who))) for q, row in later if place_of(row, who) is not None]
                got = learn_report(reader, who, text, pairs)
            elif later:
                (q, after), before = later[0], rows.get(n)
                s_before, s_after = place_of(before, who), place_of(after, who)
                others = [R.split_line(b)[1] for j, (k, b, m) in enumerate(seq) if k is not None and m == n and j != i]
                if s_after is None and s_before is not None and any(mentions(reader, t, key(s_before)) for t in others):
                    continue                                         # S の報告を消したのが、どちらの行か決まらない
                gone = [key(p) for p in ((before or {}).get("報告") or {}) if p not in (after.get("報告") or {})]
                same_answer = bool(s_after and after.get("場所") and near(key(after["場所"]), key(s_after)))
                acts = reply_acts(not others, before, after, s_before, s_after, gone, any(mentions(reader, text, g) for g in gone), same_answer) if with_acts else None
                got = learn_reply(reader, who, text, reader.read_question(q)["物"], key(s_after) if s_after is not None else None, gone, acts)
            if got is not None:
                out.append((kind + (" 替" if got[2] else ""), got[0], "%s%s%s%s" % (who, R.QUOTE_L, got[1], R.QUOTE_R)))
    return out


def learn_folders(reader, folders, kinds=(REPORT, REPLY), with_acts=True):
    """束のフォルダの並び → [(出どころ, 行いの欄, 印つきの行)]。"""
    memo, out = {}, []
    for folder in folders:
        tag = os.path.basename(os.path.normpath(folder))
        for name, story, gold in S.load_dir(folder):
            if gold is not None:
                out += [("%s/%s %s" % (tag, name, kind), col, line) for kind, col, line in learn_story(reader, story, gold, memo, kinds, with_acts)]
    return out


def as_rows(lines, name="learned"):
    """[(出どころ, 行いの欄, 印つきの行)] → 板を作る道具に渡す行 [(ファイル, 行の番号, 行い, 印つきの行)]。"""
    return [("%s:%s" % (name, src), i, col, line) for i, (src, col, line) in enumerate(lines, 1)]


def teach_only_reader(teach=None):
    """教えた例だけで作った板の読み手。"""
    import kotoyui_role_board as RB
    parse = R.make_parse()
    rb = RB.load(R.ROLE_BOARD) if os.path.exists(R.ROLE_BOARD) else None
    boards, _ = TE.build_boards(R.Reader(parse, None, rb), TE.load_teach(teach or os.path.join(ROOT, "examples", "loop2", "teach")))
    return R.Reader(parse, boards, rb)


def cmd_make(a):
    reader = teach_only_reader(a.teach)
    lines = learn_folders(reader, a.folders, tuple(a.kinds.split(",")), not a.no_acts)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 物語と人の読みから作った、教えた例（tools/kotoyui_loop2_learn.py make が書き出す。手で直さない）。\n")
        f.write("# 行いの欄の「句」= 句の札だけを教える行。束: %s。行 %d。\n" % ("、".join(os.path.basename(os.path.normpath(x)) for x in a.folders), len(lines)))
        for src, col, line in lines:
            f.write("# %s\n%s\t%s\n" % (src, col, line))
    print("束 %d、行 %d（句の札だけ %d）→ %s" % (len(a.folders), len(lines), sum(1 for _, col, _ in lines if col == PHRASE_ONLY), a.out))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("make")
    p.add_argument("folders", nargs="+")
    p.add_argument("--out", default=OUT)
    p.add_argument("--teach", default=None, help="教えた例のフォルダ（既定は examples/loop2/teach）")
    p.add_argument("--kinds", default="%s,%s" % (REPORT, REPLY), help="書き出す行の種類（報告,返事）")
    p.add_argument("--no-acts", action="store_true", help="返事の行も、句の札だけを教える")
    p.set_defaults(fn=cmd_make)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
