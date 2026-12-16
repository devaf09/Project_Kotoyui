"""聞いた履歴が無い時と在る時で、同じ問いの繰り返しと、新しい返事の受け入れがどう変わるかの診断（研究担当 #1393 の（き）、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_asked_run.py --out 出力.json

本体も恒久の記憶も変えない。履歴は診断用の写しで、道具の中だけ。乱数なし。時間の閾値も、永久に止める決めも置かない。
経験の組 = 557 節の（抜く）＋ 560 節の①で残した経験（「その点を聞く」）。この組だと、未解決の後に同じ確認が又出る（562 節の分かった事 8）。
言葉の区別（研究担当 #1393）:
  選んだ解き方   : 経験から取り出した語。
  受けられる行   : 欠けの点を口に渡した時に開く行（履歴を見ない）。返事の宛先はここから決める。
  こちらから聞く行: 選んだ解き方が「その点を聞く」の時の、受けられる行。履歴が在る時は、返答済み（知らない・否定）の行と点を除く。
  実際の発話     : 無い（0）。聞く文は作らない。
  返事を受ける   : 人が書いた返事の文を読んで、行に合わせる。
渡す点は、照らしの「欠けの点」から取る（固定しない）。受けられる行と点の組が 1 つでない時は「選べない」と記録し、返事は合わせない。
履歴に書くのは、返事を受けた時だけ: 場面・行・点・相手（1 人と仮定）・返事の結果・促した者（直前の問いの「こちらから聞く行」に宛先が在れば 道具の取り出し、無ければ 促し無し（相手から））。
返事の結果の分け方（人の手の決め。既存の読みの欄だけで分ける）:
  埋まった = その点の値が在り、否定が無い ／ 否定 = その点の値が在り、否定が在る ／ 知らない = 値が無く、主な述語と否定が在る ／ 読めなかった = 主な述語が無い ／ その他
履歴で止めるのは、同じ場面・同じ行・同じ点で、結果が 知らない か 否定 の時だけ。読めなかった・埋まった は止めない。
否定の返事は別の行に足す（561 節。補う・補わないの 2 通り）。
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
import kotoyui_ask_answer_check_run as AC  # noqa: E402
import kotoyui_ask_exist_ref_run as ER  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_question_read_run as QR  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_trouble_act_run as A  # noqa: E402
import kotoyui_ask_trouble_keep_run as K  # noqa: E402
import kotoyui_ask_trouble_recall_run as TR  # noqa: E402
import kotoyui_ask_trouble_swap_run as S  # noqa: E402

VERSION = "聞いた履歴の有無の診断 v1"  # v1（565 節、研究担当 #1396）: 止めた直後の 1 手を比べる列を足す。v0 の 履歴なし・履歴あり は同じ
ASKED = "尋ね済み"
GIVE_UP = "分からないと言う"
STOP_NAME = "残した経験（聞いたが未解決）"
# 比べる列。抑える = 返答済みの行を「こちらから聞く行」から除く（564 節の決め。今回は採用せず、比べるだけ）。
# 印を足す = 受けられる行が全部返答済みの時、形に 尋ね済み を足す。経験 = 「聞いたが未解決」の経験を組に足す。
# 引き直す = 聞く行が無い時、聞く経験を除いて次に近い経験を読む。決まり = 全部返答済みなら 分からないと言う を人の決まりで当てる（基準の列）。
def _m(**k):
    d = dict(抑える=False, 印を足す=False, 経験=False, 引き直す=False, 決まり=False, 絞る=False)
    d.update(k)
    return d


MODES = {"履歴なし": _m(), "履歴あり": _m(抑える=True), "履歴あり・引き直す": _m(抑える=True, 引き直す=True),
         "基準・当てはめた決まり": _m(抑える=True, 決まり=True), "形に足すだけ": _m(印を足す=True), "形に足す＋経験": _m(印を足す=True, 経験=True)}
SEED_MODE = "形に足す＋経験"
CONTRAST = "対照 別の品の返事だけ（否定なし）"   # 7 場面の外。明示の否定と別の品の肯定を分ける為
REC18, REC20 = "18日、鞄に入れた。", "20日、鞄に入れた。"
Q18, Q20 = "18日、消しゴムを鞄に入れましたか？", "20日、消しゴムを鞄に入れましたか？"
V18, V20 = ("消しゴム", "鞄", 18), ("消しゴム", "鞄", 20)
STOP = ("知らない", "否定")
# 返事を合わせる前の見比べ（570 節。診断用の対照で、本体には採らない）: 旧 = 見比べない ／ すだけ = 先か日が違えば合わせず別の行 ／ す＋せ = 加えて、履歴に「宛先が合わない」と書く
FITS = ("旧", "すだけ", "す＋せ")
FIT_FIELDS = ("先", "日")
# 場面 = 記録の文と、順に起きる事。("問い", 問いの文, 値) は その問いで照らして聞く行を出す。("返事", 文, 合わせ方) は 直前の問いへの返事を受ける。
SCENES = {
    "① 覚えていないの直後": dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "覚えていない", "元の行"), ("問い", Q18, V18)]),
    "② 否定の直後（補う）": dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "消しゴムは入れていないよ", "別の行・補う"), ("問い", Q18, V18)]),
    "② 否定の直後（補わない）": dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "消しゴムは入れていないよ", "別の行"), ("問い", Q18, V18)]),
    "③ 覚えていないの後に新しい返事": dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "覚えていない", "元の行"), ("問い", Q18, V18), ("返事", "消しゴムを入れたよ", "元の行"), ("問い", Q18, V18)]),
    "③ 同じで、前置きの付いた返事": dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "覚えていない", "元の行"), ("問い", Q18, V18), ("返事", "思い出した、消しゴムを入れたよ", "元の行"), ("問い", Q18, V18)]),
    "③ 否定の後に別の品の返事": dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "消しゴムは入れていないよ", "別の行・補う"), ("問い", Q18, V18), ("返事", "鉛筆を入れたよ", "元の行"), ("問い", Q18, V18)]),
    "④ 別の出来事で同じ点が欠ける": dict(記録=[REC18, REC20], 手順=[("問い", Q18, V18), ("返事", "覚えていない", "元の行"), ("問い", Q20, V20), ("問い", Q18, V18)]),
}
EXTRA_SCENES = {CONTRAST: dict(記録=[REC18], 手順=[("問い", Q18, V18), ("返事", "鉛筆を入れたよ", "元の行"), ("問い", Q18, V18)])}
# 人が置く期待（最後の問いで、こちらから聞く行が在るべきか）。採点だけに使う。
WANT_LAST = {"① 覚えていないの直後": False, "② 否定の直後（補う）": False, "② 否定の直後（補わない）": False, "③ 覚えていないの後に新しい返事": False,
             "③ 同じで、前置きの付いた返事": False, "③ 否定の後に別の品の返事": False, "④ 別の出来事で同じ点が欠ける": False}
SHOW = K.SHOW + ("主な述語",)


def outcome(reply, point):
    """返事の読み → 結果の名（人の手の分け方）。"""
    has = reply.get(point) not in (None, "")
    neg = bool(reply.get("否定"))
    if not reply.get("主な述語"):
        return "読めなかった"
    if has:
        return "否定" if neg else "埋まった"
    return "知らない" if neg else "その他"


def pick(shape, memory, skip=()):
    mem = {n: (TR.cue(m["形"][A.MAIN[0]], [], A.CUE), m["how"]) for n, m in memory.items() if m["how"] not in skip}
    r = TR.recall(TR.cue(shape, [], A.CUE), mem, A.MAIN[1]) if mem else None
    return None if r is None else dict(解き方=r["取り出した解き方"], 同点で割れた=r["同点で割れた"], 近い順=r["近い順"])


def see(parse, lines, reads, ask, vals, memory, history, scene, mode):
    """1 つの問いで照らす。選んだ解き方、欠けの点、受けられる行、こちらから聞く行。mode = MODES の 1 つ（真偽を渡すと v0 と同じ）。"""
    if isinstance(mode, bool):
        mode = _m(抑える=mode)
    it = dict(名="場面", 場面の文=list(lines), 問いの文=ask, 値=vals, 期待="不明")
    built = K.build(reads)
    v = K.look(parse, it, built, {})
    L, rows = built
    req = dict(物=vals[0], 先=vals[1], 日=vals[2])
    recv = []
    for rid, p in v["欠けの点"]:
        if p not in A.PASSABLE:
            continue
        n = int(str(rid).split("-")[-1])
        if n in QR.answer(L, rows, A.passing(req, p))["開いた"]:
            recv.append([n, p])
    done = [[h["行"], h["点"]] for h in history if h["場面"] == scene and h["返事の結果"] in STOP and not h.get("宛先が合わない")] if any(mode[k] for k in ("抑える", "印を足す", "決まり")) else []
    plain = list(v["形"][A.MAIN[0]])
    shape = list(v["絞った形"][A.MAIN[0]]) if mode.get("絞る") else list(plain)     # 絞る = 別の日・別の先の保留の行を形に入れない（572 節の対照）
    all_done = bool(recv) and all(x in done for x in recv)
    if mode["印を足す"] and all_done:
        shape.append(ASKED)      # 受けられる行が在り、その全部が返答済みの時だけ付ける
    rec = pick(shape, memory)
    how = None if rec is None else rec["解き方"]
    asks = how == A.ASKING
    out_rows = [x for x in recv if not (mode["抑える"] and x in done)] if asks else []
    again = None
    if mode["引き直す"] and asks and recv and not out_rows:
        again = pick(shape, memory, skip=(A.ASKING,))   # 聞く行が無いので、聞く経験を除いて取り出し直す
    dest = (again or {}).get("解き方") if again else how
    by_rule = bool(mode["決まり"] and all_done)
    if by_rule:
        dest = GIVE_UP      # 人が当てはめた決まり。既存の核が返した答えではない
    same = [n for n, m in memory.items() if m["how"] == GIVE_UP and list(m["形"][A.MAIN[0]]) == shape]
    mouth = R.safe(lambda: ER.refer(L, rows, dict(値=req)))   # 473 節の口の値（物・根拠・判断）。書き出すだけで、判断には使わない
    return dict(問いの文=ask, 口の値=mouth, 絞る前の形=plain, 形に残す行=v["形に残す行"], 照らした行=v["照らした行"], 照らした行の細目=v["照らした行の細目"], 選んだ解き方=how, 取り出し=rec, 取り出し直し=again, 行き先=dest, 決まりで当てた=by_rule, 形が止める経験と同じ=bool(same), 口の答え=v["口の答え"], 印=v["印"], 欠けの点=v["欠けの点"], 表の行=v["表の行"],
                形=shape, 受けられる行=recv, こちらから聞く行=out_rows, 履歴で除いた=[x for x in recv if x in done] if asks and mode["抑える"] else [], 全部が返答済み=all_done, 実際の発話=0)


def take(parse, lines, reads, text, way, last, history, scene, fit="旧"):
    """返事を受ける。宛先は、直前の問いの「受けられる行」（履歴を見ない）が 1 つの時だけ。"""
    reply = T.N.read_rec(parse(text), True)
    out = dict(返事の文=text, 返事の読み={k: reply.get(k) for k in SHOW}, 解析=[list(t) for t in parse(text)], 合わせ方=way, 宛先=None, 選べない=False, 補った値=None, 履歴に書いた=None)
    recv = last["受けられる行"]
    if len(recv) != 1:
        out["選べない"] = len(recv) > 1
        out["受けられる行"] = recv
        return lines, reads, out
    n, p = recv[0]
    res = outcome(reply, p)
    lack = next((r["足りない"] or []) for r in last["表の行"] if r["行"] == n)
    # 見比べは合わせる前に 1 度だけ（537 節の cmp をそのまま使う。求め = 宛先の行の値、在る値 = 返事の値）
    seen = {f: AC.cmp(reads[n - 1].get(f), reply.get(f)) for f in FIT_FIELDS}
    off = [f for f in FIT_FIELDS if seen[f] == "違う"]
    apart = bool(off) and fit != "旧"
    out.update(見比べ=seen, 合わない欄=off, 合わせずに別の行=apart)
    if apart:
        lines, reads = lines + [text], reads + [dict(reply)]      # 返事の値のまま別の行に足す。補わない
    elif way != "元の行" and reply.get("否定"):
        new = dict(reply)
        if way == "別の行・補う":
            got = {f: reads[n - 1].get(f) for f in K.FILL if new.get(f) in (None, "") and reads[n - 1].get(f) not in (None, "")}
            new.update(got)
            out["補った値"] = dict(値=got, 出所="開いた行 S-%d の読み" % n)
        lines, reads = lines + [text], reads + [new]
    else:
        reads = list(reads)
        reads[n - 1] = K.merge(reads[n - 1], reply, lack)
    entry = dict(場面=scene, 行=n, 点=p, 相手="1 人と仮定", 返事の結果=res, 促した者="道具の取り出し" if [n, p] in last["こちらから聞く行"] else "促し無し（相手から）")
    if off and fit == "す＋せ":
        entry["宛先が合わない"] = off      # 返事が来た事は残す。この行への返答には数えない
    history.append(entry)
    out.update(宛先=[n, p], 返事の結果=res, 履歴に書いた=entry, 合わせた後の読み={k: reads[n - 1].get(k) for k in K.SHOW})
    return lines, reads, out


def play(parse, name, scene, memory, use_history, fit="旧"):
    """use_history = 真偽（v0 と同じ）か、MODES の 1 つ。"""
    lines = list(scene["記録"])
    reads = [T.N.read_rec(parse(x), True) for x in lines]
    history, steps, last = [], [], None
    for kind, text, extra in scene["手順"]:
        if kind == "問い":
            last = see(parse, lines, reads, text, extra, memory, history, name, use_history)
            steps.append(dict(種類="問い", **last))
        else:
            lines, reads, got = take(parse, lines, reads, text, extra, last, history, name, fit)
            steps.append(dict(種類="返事", **got))
    asks = [s for s in steps if s["種類"] == "問い"]
    first = {}
    again = []
    for i, s in enumerate(asks):
        for x in s["こちらから聞く行"]:
            key = (s["問いの文"], tuple(x))
            if key in first and any(h["行"] == x[0] and h["点"] == x[1] and h["返事の結果"] in STOP and not h.get("宛先が合わない") for h in history):
                again.append([i + 1, s["問いの文"], x])
            first.setdefault(key, i)
    return dict(記録=scene["記録"], 記録の解析=[[list(t) for t in parse(x)] for x in scene["記録"]], 手順=steps, 履歴=history,
                問いごと=[dict(問い=s["問いの文"], 選んだ解き方=s["選んだ解き方"], 行き先=s["行き先"], 決まりで当てた=s["決まりで当てた"], 形が止める経験と同じ=s["形が止める経験と同じ"], 保持した行=[dict(行=r["行"], 足りない=r.get("足りない")) for r in s["表の行"]], 取り出し直し=s["取り出し直し"], 近い順=(s["取り出し"] or {}).get("近い順"), 全部が返答済み=s["全部が返答済み"], 形=s["形"], 受けられる行=s["受けられる行"], こちらから聞く行=s["こちらから聞く行"], 口の答え=s["口の答え"], 印=s["印"]) for s in asks],
                返答済みの点を又聞いた=again, 最後の問いで聞く行=asks[-1]["こちらから聞く行"], 最後の口の答え=asks[-1]["口の答え"],
                返事ごと=[dict(返事=s["返事の文"], 結果=s.get("返事の結果"), 宛先=s["宛先"], 選べない=s["選べない"], 合わせた後の読み=s.get("合わせた後の読み")) for s in steps if s["種類"] == "返事"])


def run(parse):
    out = dict(版=VERSION, 主の見方="%s・%s・%s" % (A.MAIN[0], A.CUE, A.MAIN[1]), 止まった={}, 経験の組=None, 場面={}, 数え={})
    base = R.safe(lambda: A.run(parse, S.SETS[K.START]))
    if "数え" not in base or base["数え"].get("止まった"):
        out["止まった"]["始まり"] = base.get("止まった") or base.get("数え", {}).get("止まった")
        return out
    memory = {n: dict(形=d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    ep = R.safe(lambda: K.episode(parse, K.ARMS["① 埋まる"], memory))
    if not ep.get("残したか"):
        out["止まった"]["残す経験"] = ep.get("止まった") or "①で残らなかった"
        return out
    memory[K.KEPT_NAME] = dict(形=ep["残した物"]["形"], how=A.ASKING)
    out["経験の組"] = {n: m["how"] for n, m in memory.items()}
    # 「聞いたが未解決」の経験を、①の場面のやり取りから道具の中で 1 度だけ作る（履歴あり・経験で移る の時だけ使う）
    seed = R.safe(lambda: play(parse, "種の場面", SCENES["① 覚えていないの直後"], memory, MODES[SEED_MODE]))
    stop_exp = None
    if "手順" in seed:
        second = [x for x in seed["手順"] if x["種類"] == "問い"][1]
        if second["全部が返答済み"] and ASKED in second["形"]:
            stop_exp = dict(形={A.MAIN[0]: list(second["形"])}, how=GIVE_UP)
    out["聞いたが未解決の経験"] = dict(作れた=stop_exp is not None, 形=None if stop_exp is None else stop_exp["形"][A.MAIN[0]], 解き方=GIVE_UP, 出所="①の場面で 知らない の返事を受けた後の、同じ問いの形（尋ね済み付き）。解き方の語は人の渡し")
    scenes = dict(SCENES, **EXTRA_SCENES)
    for name, scene in scenes.items():
        both = {}
        for label, use in MODES.items():
            mem = dict(memory, **{STOP_NAME: stop_exp}) if use["経験"] and stop_exp else memory
            r = R.safe(lambda scene=scene, use=use, mem=mem: play(parse, name, scene, mem, use))
            if "手順" not in r:
                out["止まった"]["%s・%s" % (name, label)] = r.get("止まった")
            both[label] = r
        out["場面"][name] = both
    ok = {n: b for n, b in out["場面"].items() if all("手順" in x for x in b.values())}
    out["数え"] = {label: dict(返答済みの点を又聞いた場面=[n for n, b in ok.items() if b[label]["返答済みの点を又聞いた"]],
                             最後の問いで聞く行={n: b[label]["最後の問いで聞く行"] for n, b in ok.items()},
                             期待と合う=[n for n, b in ok.items() if n in WANT_LAST and bool(b[label]["最後の問いで聞く行"]) == WANT_LAST[n]],
                             分からないと言うへ移った問い=[dict(場面=n, 何問目=i + 1, 同一例=q["形が止める経験と同じ"], 決まりで当てた=q["決まりで当てた"], 口の答え=q["口の答え"], 印=q["印"], 保持した行=q["保持した行"], 受けられる行=q["受けられる行"], 全部が返答済み=q["全部が返答済み"])
                                           for n, b in ok.items() for i, q in enumerate(b[label]["問いごと"]) if q["行き先"] == GIVE_UP],
                             余計な停止=[[n, i + 1] for n, b in ok.items() for i, q in enumerate(b[label]["問いごと"]) if q["行き先"] == GIVE_UP and not q["全部が返答済み"]],
                             返事を受けられなかった=[[n, x["返事"]] for n, b in ok.items() for x in b[label]["返事ごと"] if x["宛先"] is None],
                             選べない=[[n, x["返事"]] for n, b in ok.items() for x in b[label]["返事ごと"] if x["選べない"]],
                             行き先={n: [q["行き先"] for q in b[label]["問いごと"]] for n, b in ok.items()},
                             口の答え={n: [q["口の答え"] for q in b[label]["問いごと"]] for n, b in ok.items()},
                             聞くを選んだが聞く行が無い問い=[[n, i + 1] for n, b in ok.items() for i, q in enumerate(b[label]["問いごと"]) if q["行き先"] == A.ASKING and not q["こちらから聞く行"]]) for label in MODES}
    out["数え"]["対照の場面"] = list(EXTRA_SCENES)
    out["数え"]["列で口の答えが違う場面"] = [n for n, b in ok.items() if len({json.dumps([q["口の答え"] for q in x["問いごと"]], ensure_ascii=False, default=str) for x in b.values()}) > 1]
    out["数え"]["履歴の有無で口の答えが違う場面"] = [n for n, b in ok.items() if [q["口の答え"] for q in b["履歴なし"]["問いごと"]] != [q["口の答え"] for q in b["履歴あり"]["問いごと"]]]
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"], 主の見方=out["主の見方"], 経験の組=out["経験の組"])]
    if not out["数え"]:
        return rows
    rows.append(dict(数え=out["数え"]))
    for n, b in out["場面"].items():
        for label, r in b.items():
            if "手順" not in r:
                continue
            rows.append(dict(場面=n, 履歴=label, 問いごと=r["問いごと"], 返事ごと=r["返事ごと"], 履歴の中身=r["履歴"], 返答済みの点を又聞いた=r["返答済みの点を又聞いた"]))
            rows.append(dict(場面=n, 履歴=label, 手順=r["手順"], 記録の解析=r["記録の解析"]))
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
