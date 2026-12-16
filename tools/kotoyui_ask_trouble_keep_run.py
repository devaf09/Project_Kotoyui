"""解けた時の形と解き方を、道具が自分で経験の組に足すと、次の別件の動作が変わるかの診断（研究担当 #1387 の（カ）、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_keep_run.py --out 出力.json

本体も恒久の記憶も変えない。経験の組は診断用の写しで、道具の中だけ。乱数なし。専用の成功の判定は足さない。
始まりの経験の組は 557 節の（抜く）= 経験 1・2・4（「その点を聞く」の経験が無い）。
一件のやり取り（物の欠け。記録「18日、鞄に入れた。」、問い「18日、消しゴムを鞄に入れましたか？」）:
  段 0 照らす（既存）。形・欠けの点・印・口の答え。経験から取り出す解き方も出す（自分では聞かない見込み）。
  段 1 人が一度だけ確認を促す（人の手）。既存の口に 欄＝物 を渡し、開く行を見る（555 節と同じ渡し）。
  段 2 返事を既存の読みで読む（記録の文と同じ読み）。
  段 3 返事の読みを、開いた行の読みに合わせる（人の手の 1 行）: 足りない欄の値が返事に在る時だけ写す。写した時は、実行は 両方が真の時だけ真、否定は足す。
        返事に値が無ければ、行は変えない。
        宛先は、開いた行が 1 つの時だけその行（0 や複数なら何もしない）。
  段 4 合わせた読みで表を作り直し、同じ照らしと同じ口をもう一度呼ぶ（既存。新しい決めは無い）。前後の差を出す。
  段 5 残す条件（人の手の決め 1 つ）: 促した点が、段 0 では欠けの点に在り、段 4 では欠けの点に無い時だけ残す。
        残す物 = 段 0（促した時、埋まる前）の形 ＋ 解き方の語「その点を聞く」（動作 → 語 は人の手の渡し）。中身（品名・先・日）と答えは残さない。
  段 6 会話の記録を切り替えた次の別件 = 555 節の 14 問。経験の組（始まり ＋ 残した物）で、取り出す解き方と開く行を見る。
比べる物（返事と、残す所の扱い）:
  ① 埋まる返事「消しゴムを入れたよ」／② 未解決「覚えていない」／③ ①と同じで保存だけ無効／④ ②と同じで条件を見ずに保存
  ⑤ 短い返事「消しゴムだよ」／⑥ 否定の返事「消しゴムは入れていないよ」（どちらも条件の通り）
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
import kotoyui_ask_answer_check3_run as AC3  # noqa: E402
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_question_read_run as QR  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_trouble_act_run as A  # noqa: E402
import kotoyui_ask_trouble_recall_run as TR  # noqa: E402
import kotoyui_ask_trouble_swap_run as S  # noqa: E402

VERSION = "解けた時の形を自分で残す診断 v1"  # v1（561 節）: 否定の返事を別の行にする合わせ方、結果の記録、促した問いの照らし、2 件目のやり取りを足す。v0 の 6 つは同じ
START = "抜く"
EPISODE = (S.EC, "時刻の無い物の欠け")
PROMPT_POINT = "物"                      # 人が促す点
PROMPT_TEXT = "鞄に何を入れましたか？"   # 人が置く文。道具は作らず、読みもしない（記録として残すだけ）
KEPT_NAME = "残した経験"
ARMS = {
    "① 埋まる": dict(返事="消しゴムを入れたよ", 保存="条件"),
    "② 未解決": dict(返事="覚えていない", 保存="条件"),
    "③ 埋まるが保存は無効": dict(返事="消しゴムを入れたよ", 保存="無効"),
    "④ 未解決だが保存する": dict(返事="覚えていない", 保存="必ず"),
    "⑤ 短い返事": dict(返事="消しゴムだよ", 保存="条件"),
    "⑥ 否定の返事": dict(返事="消しゴムは入れていないよ", 保存="条件"),
    # 561 節（研究担当 #1390）: 否定の返事は元の行に合わせず、別の行として足す。補う = 元の行の 先・日 を別の行に写す（出所を残す）
    "⑥ 別の行・補わない": dict(返事="消しゴムは入れていないよ", 保存="条件", 合わせ方="別の行"),
    "⑥ 別の行・補う": dict(返事="消しゴムは入れていないよ", 保存="条件", 合わせ方="別の行・補う"),
}
# 2 件目のやり取り（561 節の（う）。観測だけで、次の動作には使わない）: 揃った行と物の欠けた行。1 件目で残した経験で、道具が自分で聞くかを見る。
SECOND = (TR.B, "揃った行と物の欠けた行")
SECOND_REPLIES = {"同じ物": "帽子を入れたよ", "別の物": "手帳を入れたよ"}
FILL = ("先", "日")
SHOW = ("物", "先", "日", "実行", "否定")


def merge(orig, reply, lack):
    """開いた行の読みに、返事の読みを合わせる（人の手の 1 行）。"""
    out = dict(orig)
    got = [f for f in lack if f != "実行" and reply.get(f) not in (None, "")]
    if not got:
        return out          # 足りない欄の値が返事に無ければ、行は変えない
    for f in got:
        out[f] = reply[f]
    out["実行"] = bool(orig.get("実行")) and bool(reply.get("実行"))
    out["否定"] = list(orig.get("否定") or []) + list(reply.get("否定") or [])
    return out


def build(reads):
    L, rows = E.build(reads)
    for x, r in zip(rows, reads):
        x["読み"]["否定"] = list(r.get("否定") or [])
    return L, rows


def look(parse, it, built, memory):
    """既存の照らしと口を呼び、形・欠けの点・印・答え・開く行・取り出す解き方をまとめる。"""
    L, rows = built
    v = AC3.one(parse, it, built)
    x = v["口"][TR.MOUTH]
    req = v["要求"]
    shape = {f: TR.shape_of(v, f) for f in ("結合", "分離")}
    shape_near = {f: TR.shape_of(v, f, True) for f in ("結合", "分離")}
    rec = TR.recall(TR.cue(shape[A.MAIN[0]], [], A.CUE), {n: (TR.cue(m["形"][A.MAIN[0]], [], A.CUE), m["how"]) for n, m in memory.items()}, A.MAIN[1]) if memory else None
    opened = QR.answer(L, rows, A.passing(req, PROMPT_POINT))["開いた"]
    return dict(表の行=[dict(行=r["行"], 結果=r["表"]["結果"], 足りない=r["表"].get("足りない"), 読み={k: r["読み"].get(k) for k in SHOW}) for r in rows],
                口の答え=x["答え"], 口の側=x["側"], 印=x[TR.MODE]["決めごと"][TR.RULE]["印"], 欠けの点=A.gaps(v),
                照らした行の点=[[c["行"], c["結果"], c["点"]] for c in x[TR.MODE]["照らした行"]], 形=shape, 絞った形=shape_near, 形に残す行=TR.near_rows(v), 照らした行=[c["行"] for c in x[TR.MODE]["照らした行"]],
                照らした行の細目=[dict(行=c["行"], 結果=c["結果"], 種類=c["種類"], 点=c["点"]) for c in x[TR.MODE]["照らした行"]], 促した点で開く行=opened,
                取り出し=None if rec is None else dict(解き方=rec["取り出した解き方"], 同点で割れた=rec["同点で割れた"], 近い順=rec["近い順"]))


def episode(parse, arm, memory, scene=EPISODE):
    it, _ = A.scene(*scene)
    lines = list(it["場面の文"])
    reads = [T.N.read_rec(parse(x), True) for x in lines]
    before = look(parse, it, build(reads), memory)
    reply = T.N.read_rec(parse(arm["返事"]), True)
    opened = before["促した点で開く行"]
    target = opened[0] if len(opened) == 1 else None
    way = arm.get("合わせ方", "元の行")
    out = dict(場面の文=lines, 問いの文=it["問いの文"], 促しの文=arm.get("促しの文", PROMPT_TEXT), 返事の文=arm["返事"], 合わせ方=way,
               解析=dict(記録=[[list(t) for t in parse(x)] for x in lines], 問い=[list(t) for t in parse(it["問いの文"])], 返事=[list(t) for t in parse(arm["返事"])]),
               前=before, 返事の読み={k: reply.get(k) for k in SHOW}, 宛先の行=target, 補った値=None, 足した行=None)
    after = None
    if target is not None:
        lack = next((r["足りない"] or []) for r in before["表の行"] if r["行"] == target)
        if way != "元の行" and reply.get("否定"):
            # 否定の返事は別の行にする（人の手の決め）。元の行は変えない。
            new = dict(reply)
            if way == "別の行・補う":
                got = {f: reads[target - 1].get(f) for f in FILL if new.get(f) in (None, "") and reads[target - 1].get(f) not in (None, "")}
                new.update(got)
                out["補った値"] = dict(値=got, 出所="開いた行 S-%d の読み" % target)
            reads2, it2 = reads + [new], dict(it, 場面の文=lines + [arm["返事"]])
            out["足した行"] = len(reads2)
            out["合わせた読み"] = {k: new.get(k) for k in SHOW}
        else:
            reads2, it2 = list(reads), it
            reads2[target - 1] = merge(reads[target - 1], reply, lack)
            out["合わせた読み"] = {k: reads2[target - 1].get(k) for k in SHOW}
        after = look(parse, it2, build(reads2), memory)
    had = any(p == PROMPT_POINT for _, p in before["欠けの点"])
    gone = after is not None and had and not any(p == PROMPT_POINT for _, p in after["欠けの点"])
    out.update(後=after, 促した点の欠けが消えた=gone)
    if after is None:
        out.setdefault("合わせた読み", None)
    else:
        out["前後の差"] = {k: [before[k], after[k]] for k in ("口の答え", "口の側", "印", "欠けの点", "促した点で開く行") if before[k] != after[k]}
        out["行の入り方の差"] = [[x["行"], x["結果"], y["結果"]] for x, y in zip(before["表の行"], after["表の行"]) if x["結果"] != y["結果"]]
        out["増えた行"] = [dict(行=r["行"], 結果=r["結果"], 足りない=r["足りない"], 読み=r["読み"]) for r in after["表の行"][len(before["表の行"]):]]
    # 結果の記録（561 節の（い）。残すかどうかにも、次の動作にも使わない）
    out["結果の記録"] = dict(確認の前の裏付け=next((x for x in before["形"]["分離"] if x.startswith("裏付け:")), None),
                         口の答えが変わった=after is not None and before["口の答え"] != after["口の答え"],
                         印の前後=[before["印"], None if after is None else after["印"]],
                         元の行の入り方=None if after is None or target is None else [before["表の行"][target - 1]["結果"], after["表の行"][target - 1]["結果"]],
                         行が増えた=bool(out.get("増えた行")))
    # 2 つの問いを別々に照らす: 元の問い（名指し）は 口の答え、促した問い（何を）は 促した点で開く行 が残るか
    out["促した問いは未解決のまま"] = None if after is None else bool(after["促した点で開く行"])
    keep = dict(条件=gone, 無効=False, 必ず=True)[arm["保存"]]
    out["残したか"] = keep
    out["残した物"] = dict(形=before["形"], 絞った形=before["絞った形"], 中身=[], how=A.ASKING, 結果=out["結果の記録"]) if keep else None
    return out


def second(parse, memory1):
    """2 件目: 1 件目で残した経験を入れた組で、揃った行と物の欠けた行の場面を見る。自分で聞くに成れば、返事 2 通りで前後を見る。"""
    it, _ = A.scene(*SECOND)
    reads = [T.N.read_rec(parse(x), True) for x in it["場面の文"]]
    before = look(parse, it, build(reads), memory1)
    asks = before["取り出し"] is not None and before["取り出し"]["解き方"] == A.ASKING
    out = dict(場面の文=it["場面の文"], 問いの文=it["問いの文"], 前=before, 自分で聞くに成った=asks, 人の促し=False, 返事={})
    if asks:
        for name, text in SECOND_REPLIES.items():
            out["返事"][name] = episode(parse, dict(返事=text, 保存="条件", 促しの文=None), memory1, SECOND)
    return out


def run(parse):
    out = dict(版=VERSION, 主の見方="%s・%s・%s" % (A.MAIN[0], A.CUE, A.MAIN[1]), 始まりの組=START, 比べる物={}, 比べ={}, 止まった={})
    taught = S.SETS[START]
    base = R.safe(lambda: A.run(parse, taught))
    if "数え" not in base or base["数え"].get("止まった"):
        out["止まった"]["始まり"] = base.get("止まった") or base.get("数え", {}).get("止まった")
        return out
    memory = {n: dict(形=d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    v0 = S.view(base)
    out["始まり"] = dict(経験={n: dict(形=d["形"], 解き方=d["解き方"]) for n, d in base["経験"].items()}, 問い=v0, 数え=base["数え"]["比べる物"][S.ARM])
    for name, arm in ARMS.items():
        ep = R.safe(lambda arm=arm: episode(parse, arm, memory))
        if "前" not in ep:
            out["止まった"][name] = ep.get("止まった")
            out["比べる物"][name] = dict(やり取り=ep)
            continue
        kept = {KEPT_NAME: ep["残した物"]} if ep["残したか"] else {}
        nxt = A.run(parse, taught, kept) if kept else base
        v1 = S.view(nxt)
        out["比べる物"][name] = dict(やり取り=ep, 保存の前の組=list(memory), 保存の後の組=list(memory) + list(kept), 次の別件=dict(問い=v1, 数え=nxt["数え"]["比べる物"][S.ARM]))
        out["比べ"][name] = S.compare(v0, v1, S.THREE)
    first = out["比べる物"].get("① 埋まる", {}).get("やり取り", {})
    if first.get("残したか"):
        mem1 = dict(memory, **{KEPT_NAME: dict(形=first["残した物"]["形"], how=A.ASKING)})
        out["二件目"] = R.safe(lambda: second(parse, mem1))
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"], 主の見方=out["主の見方"], 始まりの組=out["始まりの組"])]
    if "始まり" not in out:
        return rows
    def n(c):
        return dict(開いた行の数=c["開いた行の数"], 開くべきで開いた=len(c["開くべきで開いた"]), 開かなくて良いのに開いた=len(c["開かなくて良いのに開いた"]))
    rows.append(dict(一覧={k: dict(返事の読み=v["やり取り"].get("返事の読み"), 宛先の行=v["やり取り"].get("宛先の行"), 行の入り方の差=v["やり取り"].get("行の入り方の差"),
                              促した点の欠けが消えた=v["やり取り"].get("促した点の欠けが消えた"), 残したか=v["やり取り"].get("残したか"),
                              結果の記録=v["やり取り"].get("結果の記録"), 促した問いは未解決のまま=v["やり取り"].get("促した問いは未解決のまま"), 補った値=v["やり取り"].get("補った値"), 増えた行=v["やり取り"].get("増えた行"),
                              次の別件=n(v["次の別件"]["数え"]) if "次の別件" in v else None) for k, v in out["比べる物"].items()}, 始まり=n(out["始まり"]["数え"])))
    rows.append(dict(比べ=out["比べ"]))
    for k, v in out["比べる物"].items():
        ep = v["やり取り"]
        rows.append(dict(比べる物=k, やり取り={a: ep.get(a) for a in ("場面の文", "問いの文", "促しの文", "返事の文", "返事の読み", "宛先の行", "合わせ方", "合わせた読み", "補った値", "増えた行", "前後の差", "行の入り方の差", "促した点の欠けが消えた", "促した問いは未解決のまま", "結果の記録", "残したか", "残した物")}))
        rows.append(dict(比べる物=k, 前=ep.get("前"), 後=ep.get("後"), 解析=ep.get("解析")))
        if "次の別件" in v:
            rows.append(dict(比べる物=k, 次の別件={q: dict(解き方=x["解き方"], 開いた=x["開いた"], 近い順=x["近い順"]) for q, x in v["次の別件"]["問い"].items()}))
    sec = out.get("二件目")
    if sec:
        rows.append(dict(二件目={a: sec.get(a) for a in ("場面の文", "問いの文", "自分で聞くに成った", "人の促し", "止まった")}, 前=sec.get("前")))
        for name, ep in (sec.get("返事") or {}).items():
            rows.append(dict(二件目の返事=name, やり取り={a: ep.get(a) for a in ("返事の文", "返事の読み", "宛先の行", "合わせた読み", "前後の差", "行の入り方の差", "促した点の欠けが消えた", "残したか", "結果の記録", "促した問いは未解決のまま")}, 後=ep.get("後"), 解析=ep.get("解析")))
    return rows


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
