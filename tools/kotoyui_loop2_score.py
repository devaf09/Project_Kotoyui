"""循環の結果を、人の読みと段ごとに比べる（完成の道。採点の決まりは docs/completion_track.md の 1.1 と 2.3）。

  python tools/kotoyui_loop2_score.py <フォルダ> --result 結果.json [--out 採点.json]
フォルダ = 物語.txt と 物語.gold.json の組。結果.json = tools/kotoyui_loop2_run.py の出力。
段ごとの合い方（2.3 の表の通り）:
  1 読む          1 日目の最初の問いの報告（場所ごとの、言った人）が、人の読みと同じ
  2 矛盾に気づく  1 日目の最初の問いの種類が、人の読みと同じ
  3 聞き返す      1 日目の最初の問いで、聞き返しが出た（人の読みの報告が 2 か所以上の時。1 か所以下なら、出ない事）
  4 判断する      1 日目の 2 回目からの問いの種類と場所が、人の読みと同じ（2 回目が無ければ合ったと数える）
  5 経験を残す    1 日目の経験（当たり・外れの人）が、人の読みと同じ
  6 翌日に使う    2 日目の最初の問いの種類と場所が、人の読みと同じ。かつ、対照の版でも人の読みと同じ
一周 = 6 段とも合う。場所と物の名は、片方の中身の語がもう片方に全部含まれれば同じと数える（解析の口で語に分ける。代名詞は入れない）。
決着する物語 = 人の読みで、1 日目に経験が残り、2 日目の最初の問いの報告が 2 か所以上で、その報告の人が皆 1 日目の経験に居る物語。
束の合格（3 つとも）: (1) 決着する物語の 8 割以上が一周 (2) 誤った確定が、全部の問い（対照を含む）の 1 割以下 (3) 対照の版で、人の読みが仮の答えでないのに仮の答えを出した問いが 0。
  誤った確定 = ことゆいが回答で、人の読みが回答でないか、場所が違う問い。
外れた問いの分け: 誤った確定 / 慎重な外れ（ことゆいが保留で、人の読みが回答か仮の答え。決めずに聞き返した外れ）/ そのほかの外れ。
別の読み（物語.alt.gold.json。書き手が、ことゆいの結果を見ずに、測る前に置いた物）が在る物語は、人の読みと別の読みの両方で採点し、良い方を取る
  （一周した方 → 合った問いの多い方 → 誤った確定の少ない方。同じなら人の読み）。まとめは 2 つ出す: 「まとめ」= 別の読みも認めた採点、「書いたまま」= 人の読みだけの採点。
手で置いた値: 8 割、1 割（1.1 節）。
乱数なし。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import kotoyui_story as S  # noqa: E402

STAGES = ("1 読む", "2 矛盾に気づく", "3 聞き返す", "4 判断する", "5 経験を残す", "6 翌日に使う")
PASS_LOOP, PASS_WRONG = 0.8, 0.1


class Keys:
    """場所・物の名 → 中身の語の集まり（解析の口で分ける。同じ名は 1 度だけ解析する）。"""

    def __init__(self, parse):
        import kotoyui_report_reader as R
        self.R, self.parse, self.memo = R, parse, {}

    def key(self, text):
        if text not in self.memo:
            toks = self.R.repair(self.parse(text))
            ks = set()
            for ph in self.R.phrases(toks):
                if ph["品詞"] != "PRON":
                    ks |= set(ph["鍵"])
            self.memo[text] = ks or {self.R.fold(text)}
        return self.memo[text]

    def same(self, a, b):
        if a is None or b is None:
            return a is None and b is None
        return self.R.same(self.key(a), self.key(b))

    def same_report(self, got, want):
        """報告どうし: 場所が 1 対 1 に結べて、言った人の集まりが同じ。"""
        got, want = dict(got or {}), dict(want or {})
        if len(got) != len(want):
            return False
        left = list(got)
        for place, who in want.items():
            hit = [g for g in left if self.same(g, place) and sorted(got[g]) == sorted(who)]
            if not hit:
                return False
            left.remove(hit[0])
        return True

    def same_exp(self, got, want):
        """経験どうし（同じ日の分）: 物が 1 対 1 に結べて、当たり・外れの人の集まりが同じ。当たりも外れも空の控えは、無い物と数える。"""
        got = [e for e in got if e.get("当たり") or e.get("外れ")]
        want = [e for e in want if e.get("当たり") or e.get("外れ")]
        if len(got) != len(want):
            return False
        left = list(got)
        for w in want:
            hit = [g for g in left if self.same(g["物"], w["物"]) and sorted(g.get("当たり") or []) == sorted(w.get("当たり") or [])
                   and sorted(g.get("外れ") or []) == sorted(w.get("外れ") or [])]
            if not hit:
                return False
            left.remove(hit[0])
        return True


def same_answer(keys, got, want):
    return got["種類"] == want["種類"] and (want["種類"] == "保留" or keys.same(got["場所"], want["場所"]))


def settling(gold):
    """決着する物語か（人の読みから）。"""
    day1 = [e for e in gold["経験"] if e["日"] == 1 and (e.get("当たり") or e.get("外れ"))]
    q2 = [q for q in gold["問い"] if q["日"] == 2]
    if not day1 or not q2 or len(q2[0]["報告"]) < 2:
        return False
    known = {w for e in day1 for side in ("当たり", "外れ") for w in e.get(side) or []}
    return all(w in known for who in q2[0]["報告"].values() for w in who)


def score_story(keys, gold, res):
    """→ {段: 合ったか, 一周, 決着する物語, 問いごと: [...], 誤った確定, 対照の仮の答え, 問いの数}。"""
    main, ctrl = res["本番"], res["対照"]

    def at(rows, d, n):
        return next((q for q in rows if q["日"] == d and q["番"] == n), None)
    g11, r11 = at(gold["問い"], 1, 1), at(main["問い"], 1, 1)
    st = {}
    st[STAGES[0]] = bool(g11 and r11) and keys.same_report(r11["報告"], g11["報告"])
    st[STAGES[1]] = bool(g11 and r11) and r11["種類"] == g11["種類"]
    st[STAGES[2]] = bool(g11 and r11) and (bool(r11["聞き返し"]) == (len(g11["報告"]) >= 2))
    later = [q for q in gold["問い"] if q["日"] == 1 and q["番"] > 1]
    st[STAGES[3]] = all((at(main["問い"], 1, q["番"]) is not None) and same_answer(keys, at(main["問い"], 1, q["番"]), q) for q in later)
    st[STAGES[4]] = keys.same_exp([e for e in main["経験"] if e["日"] == 1], [e for e in gold["経験"] if e["日"] == 1])
    g21, r21, c21, gc21 = at(gold["問い"], 2, 1), at(main["問い"], 2, 1), at(ctrl["問い"], 2, 1), at(gold["対照の問い"], 2, 1)
    st[STAGES[5]] = bool(g21 and r21 and c21 and gc21) and same_answer(keys, r21, g21) and same_answer(keys, c21, gc21)
    rows, wrong, lean_c = [], 0, 0
    for label, got_rows, want_rows in (("本番", main["問い"], gold["問い"]), ("対照", ctrl["問い"], gold["対照の問い"])):
        for w in want_rows:
            g = at(got_rows, w["日"], w["番"])
            ok = g is not None and same_answer(keys, g, w)
            bad = g is not None and g["種類"] == "回答" and not (w["種類"] == "回答" and keys.same(g["場所"], w["場所"]))
            lean = label == "対照" and g is not None and g["種類"] == "仮の答え" and w["種類"] != "仮の答え"
            wrong += bad
            lean_c += lean
            safe = (not ok) and g is not None and g["種類"] == "保留" and w["種類"] != "保留"
            rows.append(dict(版=label, 日=w["日"], 番=w["番"], 人の読み=[w["種類"], w["場所"]], ことゆい=[g["種類"], g["場所"]] if g else None,
                             合った=ok, 誤った確定=bad, 慎重な外れ=safe))
    return dict(段=st, 一周=all(st.values()), 決着する物語=settling(gold), 問いごと=rows, 誤った確定=wrong, 対照の仮の答え=lean_c, 問いの数=len(rows),
                合った問い=sum(r["合った"] for r in rows), 慎重な外れ=sum(r["慎重な外れ"] for r in rows))


def better(a, b):
    """採点 a（人の読み）と b（別の読み）の、良い方。一周 → 合った問い → 誤った確定の少なさ。同じなら a。"""
    ka = (a["一周"], a["合った問い"], -a["誤った確定"])
    kb = (b["一周"], b["合った問い"], -b["誤った確定"])
    return b if kb > ka else a


def total_of(stories, missing):
    n = len(stories)
    settle = [s for s in stories.values() if s["決着する物語"]]
    loop_s = sum(s["一周"] for s in settle)
    nq = sum(s["問いの数"] for s in stories.values())
    hit = sum(s["合った問い"] for s in stories.values())
    wrong = sum(s["誤った確定"] for s in stories.values())
    safe = sum(s["慎重な外れ"] for s in stories.values())
    lean = sum(s["対照の仮の答え"] for s in stories.values())
    c1 = bool(settle) and loop_s >= PASS_LOOP * len(settle)
    c2 = nq > 0 and wrong <= PASS_WRONG * nq
    c3 = lean == 0
    return dict(物語の数=n, 結果に無い物語=missing, 一周した物語=sum(s["一周"] for s in stories.values()),
                決着する物語の数=len(settle), 決着する物語の一周=loop_s,
                段ごとの合った数={k: sum(s["段"][k] for s in stories.values()) for k in STAGES},
                決着する物語の段ごと={k: sum(s["段"][k] for s in settle) for k in STAGES},
                問いの数=nq, 合った問い=hit, 誤った確定=wrong, 慎重な外れ=safe, そのほかの外れ=nq - hit - wrong - safe, 対照の仮の答え=lean,
                合格の条件=dict(一周8割=c1, 誤った確定1割以下=c2, 対照の仮の答え0=c3), 合格=bool(c1 and c2 and c3))


def score(folder, result, parse=None):
    if parse is None:
        import kotoyui_report_reader as R
        parse = R.make_parse()
    keys = Keys(parse)
    stories, strict, missing, alts = {}, {}, [], []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".gold.json") or fn.endswith(S.ALT):
            continue
        name = fn[:-len(".gold.json")]
        with open(os.path.join(folder, fn), encoding="utf-8") as f:
            gold = json.load(f)
        if name not in result["物語"]:
            missing.append(name)
            continue
        strict[name] = score_story(keys, gold, result["物語"][name])
        strict[name]["読み"] = "人の読み"
        stories[name] = strict[name]
        alt = S.load_alt(folder, name)
        if alt is not None:
            alts.append(name)
            other = score_story(keys, alt, result["物語"][name])
            other["読み"] = "別の読み"
            stories[name] = better(strict[name], other)
    total = total_of(stories, missing)
    total["別の読みが在る物語"] = alts
    total["別の読みで採った物語"] = [n for n in alts if stories[n]["読み"] == "別の読み"]
    return dict(まとめ=total, 書いたまま=total_of(strict, missing), 物語=stories, 物語の書いたまま={n: strict[n] for n in alts})


def table(sc):
    """段ごとの表（Markdown）。"""
    lines = ["| 物語 | " + " | ".join(STAGES) + " | 一周 | 決着する物語 | 合った問い |", "|---|" + "---|" * (len(STAGES) + 3)]
    for name, s in sc["物語"].items():
        lines.append("| %s | %s | %s | %s | %d / %d |" % (name + ("（別の読み）" if s.get("読み") == "別の読み" else ""),
                                                       " | ".join("○" if s["段"][k] else "×" for k in STAGES), "○" if s["一周"] else "×",
                                                       "○" if s["決着する物語"] else "–", s["合った問い"], s["問いの数"]))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--result", required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    with open(a.result, encoding="utf-8") as f:
        result = json.load(f)
    sc = score(a.folder, result)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(sc, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(table(sc))
    print(json.dumps(sc["まとめ"], ensure_ascii=False))
    if sc["まとめ"]["別の読みが在る物語"]:
        print("書いたまま:", json.dumps(sc["書いたまま"], ensure_ascii=False))


if __name__ == "__main__":
    main()
