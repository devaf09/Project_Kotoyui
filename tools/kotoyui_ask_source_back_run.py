"""未確定に成った時、表の根拠の行と、出典から戻った原文で、関係がどこまで分かれるか（研究担当 #1318、測る側の claude、1 回）。

  python tools/kotoyui_ask_source_back_run.py --out 出力.json

本体と保存の形は変えない。表の出典は行の番号だけで、本体だけでは原文へ戻れない。
この道具は、試験の入力の並び（S-n = n 番目の文）を対応表として持ち、番号から原文の解析へ戻る。これは道具の中だけの別枠。
材料: 521 節の 8 組に、候補に無い第三の入れ先（缶）の後の報を、二択と単独の両方に足した 10 組。
3 通り（数えるのは 13日 の所在の口だけ）:
  現行        = 所在の口の結果（未確定 / 確定）。
  先の一致だけ = 未確定の時、根拠の行の入れ物が全部同じなら 再報、違えば 食い違いの候補。確定の時は比べない。
  出典も再参照 = 未確定の時（入れ物が同じでも違っても）、根拠のうち最初の行の出典だけを原文へ戻し、入れ先の候補を取り出す。
                候補が 2 つ以上: 後の行の入れ物が候補の中なら 具体化、外なら 食い違い。
                候補が 1 つ: 同じなら 再報、違えば 食い違い。候補が 0: 決めない。確定の時は参照しない。
  候補の取り出し方（後の報を見る前に固定。正解の名は渡さない）:
    主な動詞に直に掛かる語で、日でなく、に・へ・か が case で付く語。品詞では絞らない。
関係の名と決め方は人が置いた物（手置き）。先の一致だけで、同じ出来事か独立の証言かは決めない。
乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49_time_slot as TS  # noqa: E402
import kotoyui_ask_later_report_run as LR  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402

VERSION = "出典から原文へ戻る診断 v0"
THING, DAY = LR.THING, 13
LATERS = dict(LR.LATERS, カ="13日に小さいしおりを缶に入れた。")
RELATION = dict(LR.RELATION)
RELATION.update({("二択", "カ"): "食い違い", ("単独", "カ"): "食い違い"})
CASES = ("に", "へ", "か")


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def dst_candidates(toks):
    """主な動詞に直に掛かる語で、日でなく、に・へ・か が case で付く語（品詞では絞らない）。"""
    by, kids = {t[0]: t for t in toks}, TS._kids(toks)
    root = next((t for t in toks if t[3] == 0), None)
    if root is None:
        return []
    out = []
    for t in kids.get(root[0], []):
        case = [c[1] for c in kids.get(t[0], []) if c[4] == "case"]
        if not any(c in CASES for c in case) or LE._day(t[0], by, kids) is not None or t[1] == "日":
            continue
        out.append(dict(語=t[5], 品詞=t[2], 掛かり方=t[4], 助詞="".join(case)))
    return out


def by_dst(places):
    return "再報" if len(set(places)) == 1 else "食い違いの候補"


def by_source(cands, later_place):
    if not cands:
        return "決めない"
    if len(cands) >= 2:
        return "具体化" if later_place in cands else "食い違い"
    return "再報" if later_place == cands[0] else "食い違い"


def one(parse, first, later):
    lines = [first, later]
    L, rows = T.build(parse, lines, True)
    table = {x["ID"]: x for x in L.table()}
    at = L.at(THING, DAY)
    out = dict(文=lines, 表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["出典"], x["状態"]] for x in L.table()],
               所在の口=dict(結果=at["結果"], 答え=at["答え"], 根拠=[list(r) for r in at["根拠"]]), 現行=at["結果"])
    if at["結果"] != "未確定":
        out.update(先の一致だけ="比べない", 出典も再参照="参照しない", 参照した行=[], 候補=None)
        return out
    ids = [r[0] for r in at["根拠"]]
    places = [table[i]["入れ物"] for i in ids]
    out["先の一致だけ"] = by_dst(places)
    src = table[ids[0]]["出典"]                    # 表に在るのは番号だけ
    n = int(str(src).split("-")[-1])               # 別枠: 番号を、入力の並びの n 番目の文に対応させる
    cands = dst_candidates(parse(lines[n - 1]))
    out.update(参照した行=[src], 候補=cands, 後の行の入れ物=places[-1], 出典も再参照=by_source([c["語"] for c in cands], places[-1]))
    return out


def tally(groups, key):
    g = {}
    for name, v in groups.items():
        g.setdefault(v.get(key, "止まった"), []).append([name, v["関係"]])
    return dict(種類=len(g), 分かれ方={k: v for k, v in sorted(g.items())},
                混ざった関係={k: sorted({r for _, r in v}) for k, v in sorted(g.items()) if len({r for _, r in v}) > 1})


def run(parse):
    res = dict(版=VERSION, 解析={k: [list(t) for t in parse(v)] for k, v in {**LR.FIRSTS, **LATERS}.items()},
               初報の候補={k: safe(lambda v=v: dst_candidates(parse(v))) for k, v in LR.FIRSTS.items()}, 組={}, 数え={})
    for (f, la), rel in RELATION.items():
        v = safe(lambda f=f, la=la: one(parse, LR.FIRSTS[f], LATERS[la]))
        v["関係"] = rel
        res["組"]["%s＋%s" % (f, la)] = v
    for key in ("現行", "先の一致だけ", "出典も再参照"):
        res["数え"][key] = tally(res["組"], key)
    res["数え"]["参照した行の数"] = sum(len(v.get("参照した行") or []) for v in res["組"].values())
    res["数え"]["参照しなかった組"] = sorted(k for k, v in res["組"].items() if not (v.get("参照した行") or []))
    res["数え"]["出典も再参照の名が人の関係と同じ組"] = sorted(k for k, v in res["組"].items() if v.get("出典も再参照") == v["関係"])
    return res


def lines_of(res):
    out = [dict(数え=res["数え"], 初報の候補=res["初報の候補"])]
    for name, v in res["組"].items():
        out.append(dict(組=name, **{k: v.get(k) for k in ("関係", "表の行", "所在の口", "現行", "先の一致だけ", "参照した行", "候補", "出典も再参照", "止まった") if k in v}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
