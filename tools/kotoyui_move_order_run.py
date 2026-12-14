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

NAME = "移動の順の読み出し v0.1"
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


def run(items, parse, obj, path, times, raw=False):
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
            ent = dict(名=q["名"], 正解=want, 返事=r["返事"], 種類=r["種類"], 回答=got, 合う=got == want, 聞き返し=r["聞き返し"],
                       保留の理由=r["保留の理由"], 根拠の行=[g.get("行") for g in r["根拠"] or []],
                       正しい根拠の行=next((i + 1 for i, e in enumerate(ex) if want is not None and e["到着"] == want), None),
                       候補=r["候補"], 対照の回答=ctl, 対照が合う=ctl == want)
            if raw:
                ent["記録"] = r["記録"]
            row["問い"].append(ent)
        rows.append(row)
    return dict(版=NAME, BOT=B.VERSION, 物=obj, 道筋=path, 時点の語=times, 例=rows, まとめ=summary(rows, qs))


def summary(rows, qs):
    out = {}
    for key, grp in (("時点あり", [r for r in rows if r["時点あり"]]), ("時点なし", [r for r in rows if not r["時点あり"]])):
        per = {}
        for k, q in enumerate(qs):
            ans = [r["問い"][k] for r in grp]
            per[q["名"]] = dict(合う=sum(a["合う"] for a in ans), 対照が合う=sum(a["対照が合う"] for a in ans), 数=len(ans),
                              回答の種類=len({a["回答"] for a in ans}), 保留=sum(a["種類"] == "保留" for a in ans),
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
    ap.add_argument("--obj", required=True)
    ap.add_argument("--chain", required=True, help="出発,1 回目の先,2 回目の先,3 回目の先")
    ap.add_argument("--times", default="朝,昼,夕方")
    ap.add_argument("--ids", default="TN", help="使う例の id の頭文字")
    ap.add_argument("--raw", action="store_true", help="循環の記録を全部出力に入れる")
    ap.add_argument("--out")
    a = ap.parse_args()
    data = open(a.input, "rb").read()
    items = [x for x in json.loads(data.decode("utf-8-sig")) if x["id"][0] in a.ids]
    res = run(items, B._real_parse(), a.obj, a.chain.split(","), a.times.split(","), raw=a.raw)
    res["入力のsha256"] = hashlib.sha256(data).hexdigest()
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt)
    s = {k: {kk: vv for kk, vv in v.items() if kk != "問いごと"} for k, v in res["まとめ"].items()}
    print(json.dumps(s, ensure_ascii=False, indent=1))
    for k, v in res["まとめ"].items():
        print(k, json.dumps(v["問いごと"], ensure_ascii=False))


if __name__ == "__main__":
    main()
