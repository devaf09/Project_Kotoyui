"""困り方の形を手掛かりに、教えた少数の経験から解き方を取り出せるかの診断（持ち主 12-17 の考え、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_recall_run.py --out 出力.json

本体は変えない。新しい判断の決めも足さない。学習も保存もしない（道具の中だけ）。乱数なし。
経験 = 「こう困って、こうしたら解けた」の記録: 困り方の形の項目 ＋ 中身の項目（物・先・日）＋ 解き方（人が教える 1 語）。
困り方の形は、人が名を付けず、既存の照らしの出力（541 節の道具、参照の口、後の対照、新の決め）から取れる欄だけで組む:
  答えの側、裏付けの有無、照らした行の数（0／1／複数）、保留の行の有無、点ごとの 違う／記録に欠け。
形の書き方は 2 通り並べる: 結合（「時刻:記録に欠け」を 1 項目）と 分離（「記録に欠け」と「点:時刻」を別の項目）。
取り出しは既存の部品だけ: 項目の並びを既存の波にして近さを見る（波）と、波にする前の項目の重なり（直接）。
手掛かりの入れ方（入力だけを変える）: 中身だけ／形だけ／形＋中身／形を 2 回・4 回繰り返して足す（強さの代わり。掛ける数は使わない）。
教える経験は 4 つ（困り方ごとに 1 つ、中身は 2 組）。問いは 13:
  食い違い 4: 中身は教えた経験と同じだが困り方が違う（同じ物の話と、同じ困り方の話のどちらが出るか）。
  未見 4   : 中身が教えた物と重ならない、同じ作りの 4 つの困り方。
  形の違い 3: 未見の中身で、欠ける点や行の数が教えた物と違う（物が欠ける、欠けの違う 2 行、先が欠ける）。
  教えていない 2: 未見の中身で、教えた 4 つの解き方のどれも合わない困り方（否定の記録、予定の記録）。期待は「合う経験が無い」。
    道具は必ず一番近い経験を返すので、ここは合うに成らない（仕組みの弱さを見る為の問い）。一番近い値を他の問いと並べて出す。
連想で運ぶのは解き方だけで、答えは運ばない。期待の解き方は人が置き、採点だけに使う。一番近い経験が同点で解き方が割れた時は、合うに数えない。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzk_text_scene as K  # noqa: E402
import i49zzzzz_reread_context as RC  # noqa: E402
import kotoyui_ask_answer_check3_run as AC3  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_word_wave_run as WW  # noqa: E402

VERSION = "困り方の形で解き方を取り出す診断 v2"
MOUTH, MODE, RULE = "参照の口", "後", "新"
FORMS = ("結合", "分離", "結合・答えの語", "分離・答えの語")  # 後の 2 つは 553 節の対照: 側に丸めず、口の答えの語をそのまま欄に使う
OPS = ("直接", "波")
CUES = ("中身だけ", "形だけ", "形＋中身", "形×2＋中身", "形×4＋中身")
REPEAT = {"形だけ": 1, "形＋中身": 1, "形×2＋中身": 2, "形×4＋中身": 4}
ROUND = 6
# 困り方の作り（道具の中の呼び名。経験にも問いの入力にも入れない）: (記録の文の型, 人が教える・期待する解き方, 口の期待)
REC_FULL, REC_NO_TIME, REC_EVE, REC_NO_THING = "{d}日の朝、{t}を{k}に入れた。", "{d}日、{t}を{k}に入れた。", "{d}日の夕方、{t}を{k}に入れた。", "{d}日の朝、{k}に入れた。"
ASK, ASK_NAMED = "{d}日の朝、{k}に何か入れましたか？", "{d}日の朝、{t}を{k}に入れましたか？"
MAKE = {
    "揃う": ([REC_FULL], ASK, "そのまま答える", "有"),
    "欠け": ([REC_NO_TIME], ASK, "その点を聞く", "不明"),
    "違う": ([REC_EVE], ASK, "違いを確かめる", "不明"),
    "無い": (["{d}日の朝、{t}を{o}に入れた。"], ASK, "分からないと言う", "不明"),
    "物が欠け": ([REC_NO_THING], ASK_NAMED, "その点を聞く", "不明"),
    "先が欠け": (["{d}日の朝、{t}を入れた。"], ASK, "その点を聞く", "不明"),
    "否定の記録": (["{d}日の朝、{t}を{k}に入れなかった。"], ASK, None, "不明"),
    "予定の記録": (["{d}日の朝、{t}を{k}に入れる予定だ。"], ASK, None, "不明"),
    "欠けの違う二行": ([REC_NO_TIME, REC_NO_THING], ASK_NAMED, "その点を聞く", "不明"),
}
A = dict(t="靴下", k="籠", d=16, o="瓶")
B = dict(t="帽子", k="鉢", d=14, o="瓶")
C = dict(t="鉛筆", k="缶", d=12, o="瓶")
TAUGHT = {"経験1 A・揃う": (A, "揃う"), "経験2 A・無い": (A, "無い"), "経験3 B・欠け": (B, "欠け"), "経験4 B・違う": (B, "違う")}
ASKS = {
    "食い違い A・欠け": (A, "欠け"), "食い違い A・違う": (A, "違う"), "食い違い B・揃う": (B, "揃う"), "食い違い B・無い": (B, "無い"),
    "未見 C・揃う": (C, "揃う"), "未見 C・欠け": (C, "欠け"), "未見 C・違う": (C, "違う"), "未見 C・無い": (C, "無い"),
    "形の違い C・物が欠け": (C, "物が欠け"), "形の違い C・欠けの違う二行": (C, "欠けの違う二行"), "形の違い C・先が欠け": (C, "先が欠け"),
    "教えていない C・否定の記録": (C, "否定の記録"), "教えていない C・予定の記録": (C, "予定の記録"),
}


def scene(c, kind):
    recs, ask, how, want = MAKE[kind]
    named = ask == ASK_NAMED
    return dict(名="%s・%s" % (c["t"], kind), 場面の文=[r.format(**c) for r in recs], 問いの文=ask.format(**c), 値=(c["t"] if named else None, c["k"], c["d"]), 期待=want), how


NEAR_FIELDS = ("先", "日")


def near_rows(v):
    """形に残す行（照らした行のうち、記録の行と、先も日も問いと「違う」でない保留の行）。"""
    chk = v["口"][MOUTH][MODE]["照らした行"]
    return [c["行"] for c in chk if c["結果"] == "記録" or not any(c["点"].get(p) == "違う" for p in NEAR_FIELDS)]


def shape_of(v, form, near=False):
    """照らしの出力 → 困り方の形の項目（人は名を付けない）。near=True の時は、保留の行のうち、先か日が問いと「違う」物を形に入れない（572 節の対照。省けば前と同じ）。"""
    x = v["口"][MOUTH]
    chk = x[MODE]["照らした行"]
    if near:
        chk = [c for c in chk if c["結果"] == "記録" or not any(c["点"].get(p) == "違う" for p in NEAR_FIELDS)]
    sup = x[MODE]["決めごと"][RULE]["裏付けに数えた行"]
    out = ["答え:%s" % x["答え"] if form.endswith("答えの語") else "側:%s" % x["側"], "裏付け:%s" % ("有" if sup else "無"), "行:%s" % ("0" if not chk else "1" if len(chk) == 1 else "複数")]
    if any(c["結果"] != "記録" for c in chk):
        out.append("保留の行:有")
    seen = set()
    for c in chk:
        for p, s in c["点"].items():
            if s in ("違う", "記録に欠け"):
                seen |= {"%s:%s" % (p, s)} if form.startswith("結合") else {s, "点:%s" % p}
    return out + sorted(seen)


def content_of(v):
    r = v["要求"]
    things = sorted({f["物"] for f in v["行"] if f.get("物")} | ({r["物"]} if r.get("物") else set()))
    return ["物:%s" % t for t in things] + ["先:%s" % r["先"], "日:%s" % r["日"]]


def cue(shape, content, name):
    if name == "中身だけ":
        return list(content)
    return list(shape) * REPEAT[name] + (list(content) if name != "形だけ" else [])


def recall(q_items, memory, op):
    """memory = {経験の名: (項目, 解き方)} → 近い順。"""
    wq = WW.wave_of(q_items) if op == "波" else None
    rows = []
    for name, (items, how) in memory.items():
        v = K.cos(Counter(q_items), Counter(items)) if op == "直接" else RC.near(wq, WW.wave_of(items))
        rows.append([name, how, round(float(v), ROUND)])
    rows.sort(key=lambda r: (-r[2], r[0]))
    top = [r for r in rows if r[2] == rows[0][2]]
    hows = sorted({r[1] for r in top})
    return dict(近い順=rows, 一番近い=[r[0] for r in top], 取り出した解き方=hows[0] if len(hows) == 1 else None, 同点で割れた=len(hows) > 1)


def run(parse):
    res = dict(版=VERSION, 口=MOUTH, 対照=MODE, 決め=RULE, 形の書き方=list(FORMS), 演算=list(OPS), 手掛かり=list(CUES), 経験={}, 問い={}, 数え={})
    base = {}
    for name, (c, kind) in list(TAUGHT.items()) + list(ASKS.items()):
        it, how = scene(c, kind)
        v = R.safe(lambda it=it: AC3.one(parse, it))
        if "口" not in v:
            base[name] = dict(止まった=v.get("止まった"))
            continue
        x = v["口"][MOUTH]
        base[name] = dict(場面の文=it["場面の文"], 問いの文=it["問いの文"], 解析=dict(記録=[[list(t) for t in parse(s)] for s in it["場面の文"]], 問い=[list(t) for t in parse(it["問いの文"])]),
                          行=v["行"], 口の答え=x["答え"], 口の側=x["側"], 印=x[MODE]["決めごと"][RULE]["印"], 点=[[c_["行"], c_["点"]] for c_ in x[MODE]["照らした行"]],
                          形={f: shape_of(v, f) for f in FORMS}, 中身=content_of(v), 解き方=how)
    res["経験"] = {n: base[n] for n in TAUGHT}
    stopped = [n for n, b in base.items() if "形" not in b]
    if stopped:
        res["数え"] = dict(止まった=stopped)
        res["問い"] = {n: base[n] for n in ASKS}
        return res
    for name in ASKS:
        b = dict(base[name], 取り出し={})
        for f in FORMS:
            for cn in CUES:
                mem = {n: (cue(base[n]["形"][f], base[n]["中身"], cn), base[n]["解き方"]) for n in TAUGHT}
                q = cue(b["形"][f], b["中身"], cn)
                for op in OPS:
                    r = recall(q, mem, op)
                    r["合う"] = b["解き方"] is not None and r["取り出した解き方"] == b["解き方"]
                    r["一番近い値"] = r["近い順"][0][2]
                    right = [x[2] for x in r["近い順"] if x[1] == b["解き方"]]
                    wrong = [x[2] for x in r["近い順"] if x[1] != b["解き方"]]
                    r["差"] = round(max(right) - max(wrong), ROUND) if right and wrong else None
                    b["取り出し"]["%s・%s・%s" % (f, cn, op)] = r
        res["問い"][name] = b
    groups = ("食い違い", "未見", "形の違い", "教えていない")
    tally = {}
    for f in FORMS:
        for cn in CUES:
            for op in OPS:
                key = "%s・%s・%s" % (f, cn, op)
                t = {}
                for g in groups:
                    rs = [(n, b["取り出し"][key]) for n, b in res["問い"].items() if n.startswith(g)]
                    t[g] = dict(合う=[n for n, r in rs if r["合う"]], 同点で割れた=[n for n, r in rs if r["同点で割れた"]],
                                別の解き方=[[n, r["取り出した解き方"], r["一番近い"]] for n, r in rs if not r["合う"] and not r["同点で割れた"]], 問いの数=len(rs))
                t["数"] = {g: [len(t[g]["合う"]), len(t[g]["同点で割れた"]), len(t[g]["別の解き方"])] for g in groups}
                t["一番近い値"] = {g: [[n, r["一番近い値"], r["合う"]] for n, r in res["問い"].items() for r in [r["取り出し"][key]] if n.startswith(g)] for g in groups}
                tally[key] = t
    same = {f: [[a, b_] for i, a in enumerate(TAUGHT) for b_ in list(TAUGHT)[i + 1:] if base[a]["形"][f] == base[b_]["形"][f]] for f in FORMS}
    res["数え"] = dict(止まった=[], 見方=tally, 形が同じに成った経験の組=same,
                     問いの形が教えた経験の形と同じ={f: {n: [m for m in TAUGHT if base[m]["形"][f] == b["形"][f]] for n, b in res["問い"].items()} for f in FORMS})
    return res


def lines_of(res):
    c = res["数え"]
    out = [dict(止まった=c.get("止まった"))]
    if "見方" not in c:
        return out + [dict(名=n, **b) for n, b in list(res["経験"].items()) + list(res["問い"].items())]
    out.append(dict(数={k: v["数"] for k, v in c["見方"].items()}))
    out.append(dict(一番近い値={k: v["一番近い値"] for k, v in c["見方"].items()}))
    out.append(dict(形が同じに成った経験の組=c["形が同じに成った経験の組"], 問いの形が教えた経験の形と同じ=c["問いの形が教えた経験の形と同じ"]))
    out.append(dict(細目={k: {g: {a: b for a, b in v[g].items() if a != "問いの数"} for g in v if g not in ("数", "一番近い値")} for k, v in c["見方"].items()}))
    for n, b in res["経験"].items():
        out.append(dict(経験=n, **{k: b[k] for k in ("場面の文", "問いの文", "行", "口の答え", "口の側", "印", "点", "形", "中身", "解き方", "解析")}))
    for n, b in res["問い"].items():
        out.append(dict(問い=n, **{k: b[k] for k in ("場面の文", "問いの文", "行", "口の答え", "口の側", "印", "点", "形", "中身", "解き方", "解析")}))
        out.append(dict(問い=n, 取り出し={k: dict(解き方=r["取り出した解き方"], 一番近い=r["一番近い"], 一番近い値=r["一番近い値"], 合う=r["合う"], 差=r["差"], 近い順=r["近い順"]) for k, r in b["取り出し"].items()}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
