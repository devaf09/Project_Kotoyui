"""同じ物の 3 回の移動を、行の順を入れ替えて渡した時の読み出し（研究担当 #972・#976 の G、379 節）。観測の道具。

入力: [{"id": "T1", "lines": [3 行]}, …]（研究担当の入力ファイルの形のまま。--ids で頭文字を選ぶ）。
  python tools/kotoyui_move_order_run.py 入力.json --obj 物の名 --chain 出発,1 回目の先,2 回目の先,3 回目の先 --times 朝,昼,夕方 --out 出力.json
する事（例ごとに独立。BOT の既定の核をそのまま使う。学習・保存はしない = この道具の測定の条件）:
  1. 3 行を渡す。行ごとに解析（GiNZA）から 対象（を）・出発（から）・到着（に）・時点（読点の前の、助詞の無い頭の語）を取り出して控える。
     取り出しは助詞で拾う（掛かり先は問わない）。解析が 3 つとも述語に掛けたかは別に数える。
  2. 7 つの問いを、3 行を渡した直後の同じ状態から 1 つずつ別々に問う（問いどうしは影響しない）。返事・種類・根拠の行・候補を控える。
  3. 採点者の側の対照（核には入れない）: 取り出した 出発→到着 をつないだ唯一の鎖。鎖が作れれば、順の問い 4 つに答えられる。
     時点の語の順（朝→昼→夕方）は入力に無い知識なので、対照でも使わない。時点の問いは「その時点の語が在る行の到着」で答える。
採点（研究担当の採点表のまま）: 今 = 鎖の終わり、最初の直後 = 2 つ目、2 回目の直後 = 3 つ目、最後の直前 = 3 つ目、時点 k の直後 = k+1 つ目。
  時点の語の無い例（N）では、時点の問いは「分からない」が正しい（保留を正解に数える。場所を断定したら誤り）。
手で置いた値: 問いの文の型 7 つ（研究担当の表のまま）。しきい値は無い。乱数は使わない。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402

NAME = "移動の順の読み出し v0.5"
NULL = "（聞いていない）"                                   # 行に無い語の票の行き先（382 節。場所ではない候補）
MARGIN = 0.5                                                # 核の保留の幅（思考の波の経路の MARGIN と同じ値。成分の判定にも同じ幅を使う）
TIE = 0.1                                                   # 集計用: 候補の割合の差がこれ以下なら「競合」と数える（核の保留の条件とは別。手で置いた値）
ORDER_Q = [("今", "{o}は今どこにある？", 3), ("最初の直後", "{o}を最初に移した直後はどこにあった？", 1),
           ("2回目の直後", "{o}を2回目に移した直後はどこにあった？", 2), ("最後の直前", "{o}を最後に移す直前はどこにあった？", 2)]
TIME_Q = "{t}の移動直後、{o}はどこにあった？"


def phrase(toks, i):
    """語 i と、それに compound で付く前の語をつないだ句。"""
    by = {t[0]: t for t in toks}
    out = [by[i][5]]
    j = i - 1
    while j in by and by[j][4] == "compound" and by[j][3] in (i, j + 1):
        out.insert(0, by[j][5])
        j -= 1
    return "".join(out)


def extract(toks):
    """1 行から 対象・出発・到着・時点 を取る。助詞（を・から・に）が付いた語を、文のどこに掛かっていても拾う（最初の 1 つ）。
    時点 = 助詞の付かない、文の頭の語（読点の前）。述語 = ROOT。取れない欄は None。
    解析が述語に正しく掛けたかは別の欄「述語に掛かる」に控える（を・から・に の語が ROOT に直接掛かった数。3 が揃い）。"""
    root = next((t for t in toks if t[4] == "ROOT"), None)
    out = dict(述語=root[1] if root else None, 対象=None, 出発=None, 到着=None, 時点=None, 述語に掛かる=0)
    part = {}
    for t in toks:
        if t[4] in ("case", "mark") and t[1] in ("を", "から", "に"):
            part.setdefault(t[3], []).append(t[1])
    by = {t[0]: t for t in toks}
    for i in sorted(part):
        for pt, key in (("を", "対象"), ("から", "出発"), ("に", "到着")):
            if pt in part[i] and out[key] is None:
                out[key] = phrase(toks, i)
                out["述語に掛かる"] += bool(root) and by[i][3] == root[0]
    if len(toks) > 1 and toks[1][2] == "PUNCT" and toks[0][0] not in part:
        out["時点"] = toks[0][5]
    return out


def time_marked(parse):
    """比較用の解析の包み（380 節、道具の中だけ）: 行の頭の、助詞の付かない語（読点の前。述語に掛かる）を、品詞に関わらず「名」（NOUN・obl）として渡す。
    GiNZA は時点の語を、語によって副詞（ADV・advmod）にも名詞（NOUN・obl）にも読む。名詞に読まれた時だけ循環がその語を行の名として控える（379 節の補い）。
    それを全部の時点の語にそろえるだけで、ほかは何も変えない。問いの文は変えない（読点の前の語に助詞が無い行だけが対象）。手で置いた決まり: この 1 つ。"""
    def wrapped(text):
        toks = [tuple(t) for t in parse(text)]
        if len(toks) > 2 and toks[1][2] == "PUNCT" and toks[0][2] in ("ADV", "NOUN") and not text.rstrip().endswith(("？", "?")):
            root = next((t for t in toks if t[4] == "ROOT"), None)
            if root and toks[0][3] == root[0] and not any(t[3] == toks[0][0] and t[4] == "case" for t in toks):
                t = toks[0]
                toks[0] = (t[0], t[1], "NOUN", t[3], "obl", t[5])
        return toks
    return wrapped


def judge(sup):
    """支持の表 {場所: 支持} → (状態, 答え)。核と同じ決め方: 候補 0 → 未確定、1 → その場所、1 位と 2 位の差が MARGIN 以上 → 1 位、足りなければ割れ。"""
    rank = sorted(((v, k) for k, v in sup.items() if v > 1e-6), reverse=True)
    if not rank:
        return "未確定", None
    if len(rank) == 1 or rank[0][0] - rank[1][0] >= MARGIN:
        return "回答", rank[0][1]
    return "割れ", None


def split_votes(lines, question, parse):
    """問いの票を、問いの語ごとの成分に分けて読む（381 節、道具の中だけ。核は変えない）。
    成分の読み方: 問いの名（核が問いの物として拾う語）ごとに、「その語はどこ？」とだけ、3 行を渡した直後の別々の写しに問う。その候補の支持 = その語の成分。
    語の分け方（語の一覧は使わない。渡した行から数える）: その語が出た行の数 ÷ 行の数。全部の行に出た語 = 共通の語（行を区別しない）。一部の行に出た語 = 区別できる語。どの行にも無い語 = 行に無い語。
    見方 4 つ:
      新しさ = 共通の語の成分の和（同じ物の新しい報告が前の報告を取り下げるので、今残っている票に成る）。
      重なり = 区別できる語の成分の和（問いの語が在る行の票）。
      合流・足す = 全部の成分の和（今の核と同じ。同じ行を二重に数えない様に、成分は語ごとに 1 回ずつ）。
      合流・区別の重み = 成分に（1 − 出た行の数 ÷ 行の数）を掛けて足す。共通の語は 0、区別できる語は大きい。区別できる語の票が 1 つも無い時は、足すと同じにする（手で置いた決まり 1 つ）。
    報告者の票は増やさない（読むだけ）。時点の語の一覧も、優先の決まりも置かない。"""
    import i49zzzzz_shiori_where as W
    nouns = []
    for n in W.items_of(question, parse):
        if n not in nouns:
            nouns.append(n)
    n_lines = len(lines)
    comp = []
    for n in nouns:
        df = sum(any(x["句"] == n for r in W.rows_of(l, parse) for x in r["名詞"]) for l in lines)
        bot = B.Bot(parse=parse)
        for l in lines:
            bot.say(l)
        r = bot.ask(n + "はどこ？")
        sup = {c["場所"]: float(c["支持"]) for c in r["記録"].get("候補") or []}
        kind = "共通の語" if df == n_lines else "区別できる語" if df else "行に無い語"
        comp.append(dict(語の番号=len(comp), 出た行の数=df, 種類=kind, 重み=round(1 - df / n_lines, 4) if df else 0.0, 支持=sup))
    def add(rows, w=lambda c: 1.0):
        out = {}
        for c in rows:
            for k, v in c["支持"].items():
                out[k] = out.get(k, 0.0) + w(c) * v
        return out
    views = {"新しさ": add([c for c in comp if c["種類"] == "共通の語"]), "重なり": add([c for c in comp if c["種類"] == "区別できる語"]),
             "合流・足す": add(comp)}
    weighted = add(comp, lambda c: c["重み"])
    views["合流・区別の重み"] = weighted if any(v > 1e-6 for v in weighted.values()) else dict(views["合流・足す"])
    return dict(成分=comp, 区別できる語の票が在る=any(v > 1e-6 for v in weighted.values()),
                見方={k: dict(支持={a: round(b, 4) for a, b in v.items()}, 状態=judge(v)[0], 答え=judge(v)[1]) for k, v in views.items()})


VIEWS = ("新しさ", "重なり", "合流・足す", "合流・区別の重み")


def null_view(sp):
    """382 節の見方「聞いていないを候補に置く」: 381 節の成分から読み直す（新しく問わない）。
    成分に（1 − 出た行の数 ÷ 行の数）を掛けて足すのは 区別の重み と同じ。違いは 2 つ。
    行に無い語（出た行 0、重み 1）の票を捨てずに、場所ではない候補 NULL に 1 語につき 1 入れる。
    区別できる語の票が無い時に「足すと同じにする」決まり（381 節の手で置いた決まり）は使わない。代わりに、問いの語が全部 共通の語 の時だけ、その成分をそのまま読む
    （重みが全部 0 で、行に無い語も無い = 問いが行を選ばない時。これは残る手で置いた決まり 1 つ）。
    決め方は核と同じ（judge）。NULL が 1 位で回答に成った時は「聞いていない」= 保留として数える。"""
    comp = sp["成分"]
    if all(c["種類"] == "共通の語" for c in comp):
        sup = {}
        for c in comp:
            for k, v in c["支持"].items():
                sup[k] = sup.get(k, 0.0) + v
    else:
        sup = {}
        for c in comp:
            for k, v in c["支持"].items():
                sup[k] = sup.get(k, 0.0) + c["重み"] * v
        miss = sum(c["種類"] == "行に無い語" for c in comp)
        if miss:
            sup[NULL] = float(miss)
    state, ans = judge(sup)
    return dict(支持={a: round(b, 4) for a, b in sup.items()}, 状態="聞いていない" if ans == NULL else state, 答え=None if ans == NULL else ans)


def reread(res):
    """既に測った出力（--split 付き）から、382 節の見方を数え直す。→ 問いの組ごとの数。"""
    groups = (("今", [0]), ("順の問い", [1, 2, 3]), ("時点の問い", [4, 5, 6]))
    out = {}
    for key, timed in (("時点あり", True), ("時点なし", False)):
        out[key] = {}
        for gname, idx in groups:
            ents = [r["問い"][k] for r in res["例"] if r["時点あり"] == timed for k in idx]
            vs = [(e, null_view(e["票の成分"])) for e in ents]
            core_wrong = sum(e["回答"] is not None and e["回答"] != e["正解"] for e in ents)
            out[key][gname] = dict(数=len(ents), 核の合う=sum(e["合う"] for e in ents), 核の誤った断定=core_wrong,
                                   合う=sum(v["答え"] == e["正解"] for e, v in vs), 誤った断定=sum(v["答え"] is not None and v["答え"] != e["正解"] for e, v in vs),
                                   回答=sum(v["状態"] == "回答" for e, v in vs), 割れ=sum(v["状態"] == "割れ" for e, v in vs),
                                   聞いていない=sum(v["状態"] == "聞いていない" for e, v in vs), 未確定=sum(v["状態"] == "未確定" for e, v in vs))
    return out


def chain(ex):
    """採点者の側の対照: 出発→到着 をつないだ鎖（唯一に作れた時だけ）。→ 場所の並び か None。"""
    edges = [(e["出発"], e["到着"]) for e in ex]
    if any(a is None or b is None for a, b in edges):
        return None
    tos = {b for _, b in edges}
    start = [a for a, _ in edges if a not in tos]
    nxt = dict(edges)
    if len(start) != 1 or len(nxt) != len(edges):
        return None
    out = [start[0]]
    while out[-1] in nxt and len(out) <= len(edges):
        out.append(nxt[out[-1]])
    return out if len(out) == len(edges) + 1 else None


def questions(obj, times):
    qs = [dict(名=n, 文=q.format(o=obj), 鎖の位置=k, 時点=None) for n, q, k in ORDER_Q]
    qs += [dict(名=f"時点{k + 1}", 文=TIME_Q.format(t=t, o=obj), 鎖の位置=k + 1, 時点=t) for k, t in enumerate(times)]
    return qs


def run(items, parse, obj, path, times, raw=False, split=False):
    qs = questions(obj, times)
    rows = []
    for it in items:
        lines = it["lines"]
        ex = [extract(parse(l)) for l in lines]
        timed = all(e["時点"] in times for e in ex)
        ch = chain(ex)
        row = dict(id=it["id"], 時点あり=timed, 取り出し=ex, 対照の鎖=ch, 対照の鎖が合う=ch == path, 問い=[])
        for q in qs:
            bot = B.Bot(parse=parse)
            for l in lines:
                bot.say(l)
            r = bot.ask(q["文"])
            want = path[q["鎖の位置"]] if (q["時点"] is None or timed) else None      # None = 分からないが正しい
            got = r["回答"] if r["種類"] != "保留" else None
            if q["時点"] is None:
                ctl = ch[q["鎖の位置"]] if ch else None
            else:
                ctl = next((e["到着"] for e in ex if e["時点"] == q["時点"]), None)
            sh = {c["場所"]: c["割合"] for c in r["候補"] or []}
            top = max(sh.values()) if sh else None
            line_place = next((e["到着"] for e in ex if q["時点"] is not None and e["時点"] == q["時点"]), None)   # 時点の語の在る行の到着
            ent = dict(名=q["名"], 正解=want, 時点の行の到着の割合=sh.get(line_place) if line_place else None,
                       時点の行が単独の首位=bool(line_place) and sh.get(line_place) == top and list(sh.values()).count(top) == 1 and (len(sh) < 2 or top - sorted(sh.values())[-2] > TIE),
                       時点の行が競合=bool(line_place) and line_place in sh and top is not None and 0 < top - sh[line_place] <= TIE or (bool(line_place) and sh.get(line_place) == top and len(sh) > 1 and top - sorted(sh.values())[-2] <= TIE), 返事=r["返事"], 種類=r["種類"], 回答=got, 合う=got == want, 聞き返し=r["聞き返し"],
                       保留の理由=r["保留の理由"], 根拠の行=[g.get("行") for g in r["根拠"] or []],
                       正しい根拠の行=next((i + 1 for i, e in enumerate(ex) if want is not None and e["到着"] == want), None),
                       候補=r["候補"], 対照の回答=ctl, 対照が合う=ctl == want)
            if split:
                sp = split_votes(lines, q["文"], parse)
                for v in sp["見方"].values():
                    v["合う"] = v["答え"] == want
                ent["票の成分"] = sp
                ent["足すが核と同じ"] = sp["見方"]["合流・足す"]["答え"] == got
            if raw:
                ent["記録"] = r["記録"]
            row["問い"].append(ent)
        rows.append(row)
    out = dict(版=NAME, BOT=B.VERSION, 物=obj, 道筋=path, 時点の語=times, 例=rows, まとめ=summary(rows, qs))
    if split:
        out["成分のまとめ"] = split_summary(rows, qs)
    return out


def split_summary(rows, qs):
    """見方ごとに、問いの組（今・順の 3 つ・時点の 3 つ）× 時点あり／なしで、合う・回答・割れ・未確定 を数える。"""
    groups = (("今", [0]), ("順の問い", [1, 2, 3]), ("時点の問い", [4, 5, 6]))
    out = {}
    for key, grp in (("時点あり", [r for r in rows if r["時点あり"]]), ("時点なし", [r for r in rows if not r["時点あり"]])):
        out[key] = {}
        for gname, idx in groups:
            ents = [r["問い"][k] for r in grp for k in idx]
            d = dict(数=len(ents), 核の合う=sum(e["合う"] for e in ents), 足すが核と同じ=sum(e["足すが核と同じ"] for e in ents),
                     区別できる語の票が在る=sum(e["票の成分"]["区別できる語の票が在る"] for e in ents))
            for v in VIEWS:
                vs = [e["票の成分"]["見方"][v] for e in ents]
                d[v] = dict(合う=sum(x["合う"] for x in vs), 回答=sum(x["状態"] == "回答" for x in vs), 割れ=sum(x["状態"] == "割れ" for x in vs),
                            未確定=sum(x["状態"] == "未確定" for x in vs))
            out[key][gname] = d
    return out


def custom(items, parse, question, expect, trap=None, raw=False):
    """問いを 1 つだけ、例ごとの期待つきで問う（383 節。研究担当 #991 の、同じ時点に 2 回動く例）。381 節の見方 4 つを並べる。
    expect = {id: 正しい場所}。trap = 実行されていない行（予定）の到着。そこを答えたら「予定への誤った断定」に数える。"""
    rows = []
    for it in items:
        lines = it["lines"]
        ex = [extract(parse(l)) for l in lines]
        want = expect[it["id"]]
        bot = B.Bot(parse=parse)
        for l in lines:
            bot.say(l)
        r = bot.ask(question)
        got = r["回答"] if r["種類"] != "保留" else None
        sp = split_votes(lines, question, parse)
        for v in sp["見方"].values():
            v["合う"] = v["答え"] == want
            v["予定を答えた"] = trap is not None and v["答え"] == trap
            v["答えの行"] = [i + 1 for i, e in enumerate(ex) if v["答え"] is not None and e["到着"] == v["答え"]]
        row = dict(id=it["id"], 行の数=len(lines), 取り出し=ex, 対照の鎖=chain(ex), 種類=r["種類"], 回答=got, 合う=got == want,
                   予定を答えた=trap is not None and got == trap, 聞き返し=r["聞き返し"], 保留の理由=r["保留の理由"],
                   根拠の行=[g.get("行") for g in r["根拠"] or []], 正しい根拠の行=[i + 1 for i, e in enumerate(ex) if e["到着"] == want],
                   候補=r["候補"], 票の成分=sp, 足すが核と同じ=sp["見方"]["合流・足す"]["答え"] == got)
        if raw:
            row["記録"] = r["記録"]
        rows.append(row)
    tally = {}
    for key in sorted({r["id"][0] for r in rows}):
        grp = [r for r in rows if r["id"][0] == key]
        d = dict(数=len(grp), 核の合う=sum(r["合う"] for r in grp), 核の保留=sum(r["種類"] == "保留" for r in grp),
                 核が予定を答えた=sum(r["予定を答えた"] for r in grp), 足すが核と同じ=sum(r["足すが核と同じ"] for r in grp),
                 対照の鎖が作れた=sum(r["対照の鎖"] is not None for r in grp))
        for v in VIEWS:
            vs = [r["票の成分"]["見方"][v] for r in grp]
            d[v] = dict(合う=sum(x["合う"] for x in vs), 回答=sum(x["状態"] == "回答" for x in vs), 割れ=sum(x["状態"] == "割れ" for x in vs),
                        未確定=sum(x["状態"] == "未確定" for x in vs), 予定を答えた=sum(x["予定を答えた"] for x in vs))
        tally[key] = d
    return dict(版=NAME, BOT=B.VERSION, 問い=question, 例=rows, まとめ=tally)


def summary(rows, qs):
    out = {}
    for key, grp in (("時点あり", [r for r in rows if r["時点あり"]]), ("時点なし", [r for r in rows if not r["時点あり"]])):
        per = {}
        for k, q in enumerate(qs):
            ans = [r["問い"][k] for r in grp]
            per[q["名"]] = dict(合う=sum(a["合う"] for a in ans), 対照が合う=sum(a["対照が合う"] for a in ans), 数=len(ans),
                              回答の種類=len({a["回答"] for a in ans}), 保留=sum(a["種類"] == "保留" for a in ans),
                              時点の行が単独の首位=sum(a["時点の行が単独の首位"] for a in ans), 時点の行が競合=sum(a["時点の行が競合"] for a in ans),
                              聞き返しの文=sorted({a["聞き返し"] for a in ans if a["聞き返し"]}),
                              聞き返し=sum(a["聞き返し"] is not None for a in ans))
        alla = [a for r in grp for a in r["問い"]]
        last = sum(a["回答"] == r["取り出し"][-1]["到着"] for r in grp for a in r["問い"])
        out[key] = dict(例=len(grp), 問い=len(alla), 合う=sum(a["合う"] for a in alla), 対照が合う=sum(a["対照が合う"] for a in alla),
                        最後の行の到着と同じ回答=last, 例の中で回答が全部同じ=sum(len({a["回答"] for a in r["問い"]}) == 1 for r in grp),
                        根拠の行が正しい=sum(a["正しい根拠の行"] is not None and a["根拠の行"] == [a["正しい根拠の行"]] for a in alla),
                        取り出しが揃った行=sum(all(e[k] for k in ("対象", "出発", "到着")) for r in grp for e in r["取り出し"]),
                        述語に3つとも掛かった行=sum(e["述語に掛かる"] == 3 for r in grp for e in r["取り出し"]),
                        時点が取れた行=sum(e["時点"] is not None for r in grp for e in r["取り出し"]), 行=sum(len(r["取り出し"]) for r in grp),
                        対照の鎖が合う=sum(r["対照の鎖が合う"] for r in grp), 問いごと=per)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--obj")
    ap.add_argument("--chain", help="出発,1 回目の先,2 回目の先,3 回目の先")
    ap.add_argument("--times", default="朝,昼,夕方")
    ap.add_argument("--ids", default="TN", help="使う例の id の頭文字")
    ap.add_argument("--raw", action="store_true", help="循環の記録を全部出力に入れる")
    ap.add_argument("--mark-time", action="store_true", help="比較: 行の頭の時点の語を、品詞に関わらず名として渡す（380 節）")
    ap.add_argument("--split", action="store_true", help="問いの票を語ごとの成分に分けて読む（381 節。核は変えない）")
    ap.add_argument("--ask", help="問いを 1 つだけ問う（383 節）。--expect と組で使う")
    ap.add_argument("--expect", help="例ごとの正しい場所。A1=場所,A2=場所,… の形")
    ap.add_argument("--trap", help="予定の行の到着（そこを答えたら、予定への誤った断定に数える）")
    ap.add_argument("--reread", action="store_true", help="input を --split 付きの出力として読み、382 節の見方を数え直す（新しく問わない）")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.reread:
        data = open(a.input, "rb").read()
        res = dict(版=NAME, 元の出力のsha256=hashlib.sha256(data).hexdigest(), 見方="聞いていないを候補に置く", 数=reread(json.loads(data.decode("utf-8"))))
        if a.out:
            open(a.out, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
        for k, v in res["数"].items():
            for g, d in v.items():
                print("読み直し", k, g, json.dumps(d, ensure_ascii=False))
        return
    data = open(a.input, "rb").read()
    if a.ask:
        items = json.loads(data.decode("utf-8-sig"))
        parse = B._real_parse()
        res = custom(items, time_marked(parse) if a.mark_time else parse, a.ask, dict(x.split("=") for x in a.expect.split(",")), trap=a.trap, raw=a.raw)
        res["入力のsha256"], res["時点の語を名として渡す"] = hashlib.sha256(data).hexdigest(), a.mark_time
        if a.out:
            open(a.out, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
        for k, v in res["まとめ"].items():
            print("まとめ", k, json.dumps(v, ensure_ascii=False))
        for r in res["例"]:
            print("例", r["id"], json.dumps(dict(種類=r["種類"], 合う=r["合う"], 予定=r["予定を答えた"], 根拠の行=r["根拠の行"], 正しい行=r["正しい根拠の行"],
                                               聞き返し=r["聞き返し"] is not None, 鎖=r["対照の鎖"] is not None,
                                               語=[(c["種類"], c["出た行の数"]) for c in r["票の成分"]["成分"]],
                                               見方={k: (v["状態"], v["合う"], v["予定を答えた"], v["答えの行"]) for k, v in r["票の成分"]["見方"].items()}), ensure_ascii=False))
        return
    items = [x for x in json.loads(data.decode("utf-8-sig")) if x["id"][0] in a.ids]
    parse = B._real_parse()
    res = run(items, time_marked(parse) if a.mark_time else parse, a.obj, a.chain.split(","), a.times.split(","), raw=a.raw, split=a.split)
    res["時点の語を名として渡す"] = a.mark_time
    res["入力のsha256"] = hashlib.sha256(data).hexdigest()
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt)
    s = {k: {kk: vv for kk, vv in v.items() if kk != "問いごと"} for k, v in res["まとめ"].items()}
    print(json.dumps(s, ensure_ascii=False, indent=1))
    for k, v in res["まとめ"].items():
        print(k, json.dumps(v["問いごと"], ensure_ascii=False))
    for k, v in res.get("成分のまとめ", {}).items():
        for g, d in v.items():
            print("成分", k, g, json.dumps(d, ensure_ascii=False))


if __name__ == "__main__":
    main()
