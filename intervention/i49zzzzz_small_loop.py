"""小さな認知循環 v0.1（責任者 12/09 15:25「今ある機構をつないで、一度、小さな認知循環を通してみたい」）。

新しい機構は足さない。今ある部品を 1 本につなぐだけの薄い通し口:
  読む            = 問いの入口 v0.9 の hear（出どころで数える思考の波）
  矛盾に気づく    = 場所の問いの保留「報告が割れた」と、保留の内訳（候補と出どころ）
  聞き返す        = v0.7 の ask_back（決まった質問を 1 回）。返事は台本の次の行（相手が答える。参照試験）
  判断する        = 入口の回答。割れた保留で、出どころの経験が候補を 1 つ出す時だけ「仮の答え」と書く（下の決まり）
  経験を残す      = 出どころの経験 v0.1（割れた保留が後で回答に変わった時だけ、支持・反証を出典付きで足す）
  翌日に使う      = 日ごとに会話の状態（波）は作り直し、経験だけを持ち越す。次の日の割れた保留で、経験の読みが判断に出る
判断の欄（この通し口で足した唯一の決まり）:
  回答      = 入口が回答を出した（中身と出所は入口のまま）
  仮の答え  = 入口は保留（報告が割れた）で、出どころの経験の「経験からの候補」が有る。中身 = その候補、出所 = 出どころの経験、経験の出典を付ける
  保留      = それ以外の保留（理由は入口のまま）
入口の回答そのものは変えない（保留は保留のまま）。仮の答えは解答成功に数えない（採点では保留と分けて別の欄に数える）。
手で置いた値: 判断の 3 つの名、日ごとに波を作り直して経験だけ持ち越す事。しきい値・係数は無い。
time=True（開発用、394 節）: 時の欄 v0.1（i49_time_slot）を入口の横に置き、行ごと・問いごとの欄を記録と覗き口に写す。
  回答・聞き返し・経験には使わない（記録だけ）。欄は日ごとに作り直す（前の日の欄は持ち越さない）。
"""
from __future__ import annotations

import i49zzzzz_event_note as N
import i49zzzzz_probe as P
import i49zzzzz_situation_front as F
import i49_time_slot as TS
import i49zzzzz_source_exp as E

VERSION = "小さな認知循環 v0.1"
ANSWER, LEAN, HOLD = "回答", "仮の答え", "保留"
PT_JUDGE, PT_DAY = "循環.判断", "循環.日"
PT_REFER = "循環.指示の語"
PT_NOTE = "循環.控え"
PT_LINK = "循環.経路の使用"
PT_TIME = "循環.時の欄"


def new():
    """持ち越す物は経験だけ。"""
    return dict(版=VERSION, 日=0, 経験=E.new())


def judge(answer, lean, exp):
    """入口の回答と経験の読み → 判断の欄。"""
    if answer["回答"] != F.S.HOLD:
        P.mark(PT_JUDGE, ANSWER)
        return dict(種類=ANSWER, 中身=answer["回答"], 出所=answer["回答の出所"], 経験の出典=[])
    if lean and lean["経験からの候補"] is not None:
        who = [s for r in lean["候補ごと"] if r["場所"] == lean["経験からの候補"] for s in r["出どころ"]]
        P.mark(PT_JUDGE, LEAN, 出どころ=who)
        return dict(種類=LEAN, 中身=lean["経験からの候補"], 出所=E.VERSION,
                    経験の出典=[dict(出どころ=e["出どころ"], 結果=e["結果"], 日=e["出典"].get("日"), 物=e["出典"]["物"]) for e in exp["経験"] if e["出どころ"] in who])
    P.mark(PT_JUDGE, HOLD + ": " + ("経験の読みが無い（割れた保留でない）" if not lean else "経験から候補が出ない"), 保留の理由=answer["保留の理由"])
    return dict(種類=HOLD, 中身=None, 出所=None, 理由=answer["保留の理由"], 経験の出典=[])


def day(mind, steps, parse, say=None, mark=False, refer=False, note=False, link=False, time=False):
    """1 日分の台本（行・問い・待つ の並び）を通す。→ (新しい持ち越し, 問いごとの記録)。say = 文にする関数（無ければ文なし）。
    会話の状態は日ごとに作り直す。経験と、決着していない控えは持ち越す。"""
    today = mind["日"] + 1
    t, exp, rows = F.open_talk(version=F.VERSION9, mark=mark), mind["経験"], []
    notes, slots = [], []
    P.mark(PT_DAY, "始まり", 日=today, 持ち越した経験=len(exp["経験"]), 持ち越した控え=len(exp["未確認"]))
    for st in steps:
        assert len(st) == 1 and set(st) <= {"行", "問い", "待つ"}, st
        if "行" in st:
            t = F.hear(t, st["行"], parse)
            if note:                                             # 開発用: 質問の前に、言及と出来事の関係を控える（記録だけ）
                notes.append(N.note(len(t["行"]), st["行"], parse))
            if time:                                             # 開発用: 時の欄（記録だけ。394 節）
                slots.append(TS.read_line(len(t["行"]), parse(st["行"]), slots))
        elif "待つ" in st:
            t = F.wait(t, st["待つ"])
        else:
            ways = N.paths(notes, t["行"], parse) if note else None   # 問いを読む前に作る（問いは使わない）
            if link:                                             # 開発用: 終わりまで辿れた経路だけを、今回の場所の読み出しに渡す
                assert note and mark
                fin = [dict(後=[w["言及"]["行"], w["言及"]["位置"]], 前=[w["終わり"]["行"], w["終わり"]["位置"]]) for w in ways if w["終わり"]]
                a = F.ask(t, st["問い"], parse, links=fin)
            else:
                a = F.ask(t, st["問い"], parse)
            if (a["物の場所"] or {}).get("問いの物"):
                done = E.settle(exp, a)
                done = dict(done, 経験=[e if "日" in e["出典"] else dict(e, 出典=dict(e["出典"], 日=today)) for e in done["経験"]])
                exp = E.note(done, a)
            ln = E.lean(exp, a)
            t, q = F.ask_back(t, a)
            rows.append(dict(日=today, 問い=st["問い"], 受けた行=len(t["行"]), 入口の回答=a["回答"], 回答の出所=a["回答の出所"], 保留の理由=a["保留の理由"],
                             保留の内訳=a.get("保留の内訳"), 根拠=a["根拠"], 聞き返し=q, 経験の読み=ln, 判断=judge(a, ln, exp),
                             経験=[dict(出どころ=e["出どころ"], 結果=e["結果"], 物=e["出典"]["物"], 日=e["出典"]["日"]) for e in exp["経験"]],
                             未確認=[p["物"] for p in exp["未確認"]], 辿り=a["辿り"], 文=say(a, st["問い"]) if say else None,
                             候補=[dict(場所=c["場所"], 支持=float(c["支持"])) for c in (a.get("思考の波") or {}).get("候補") or []]))   # 記録だけ（BOT の候補の割合の為。判断は変えない）
            if link:                                             # 読み出しに使った経路を、記録と覗き口に写す（304 節。回答は変えない）
                used = (a.get("思考の波") or {}).get("経路の使用")
                rows[-1]["経路の使用"] = used
                P.mark(PT_LINK, "使った対 " + str(len(used or [])) if used is not None else "場所の問いの道でない",
                       渡した経路=fin, 使った対=[dict(後=u["後"], 前=u["前"], 置き換えた組の数=len(u["置き換えた組"])) for u in used or []])
            if time:
                qs = TS.read_line("問い", parse(st["問い"]), slots)
                rows[-1]["時の欄"] = dict(版=TS.VERSION, 行ごと=slots[:], 問い=qs, 回答への使用="未接続（記録だけ）")
                P.mark(PT_TIME, "行 " + str(len(slots)), 版=TS.VERSION, 行ごと=slots[:], 問い=qs)
            if note:
                rows[-1]["控え"] = dict(版=N.VERSION, 行ごと=notes[:], 経路=ways, 回答への使用="未接続（記録だけ）")
                P.mark(PT_NOTE, "経路 " + str(len(ways)), 版=N.VERSION, 控えた行=len(notes), 経路=ways)
            if refer:                                            # 観測の時だけ: 入口の「指示の語」の欄を記録と覗き口に写す（回答・票は変えない）
                rows[-1]["指示の語"] = a["指示の語"]
                side = a["指示の語"]["指す側"]
                P.mark(PT_REFER, "指す側 " + str(len(side)), 版=a["指示の語"]["版"], 回答への使用=a["指示の語"]["回答への使用"],
                       指す側=[dict(行=r["行"], 位置=r["位置"], 状態=r["状態"], 理由=r["理由"], 候補の数=len(r["候補"]),
                                 指し先=dict(行=int(r["指し先"]["行"]), 位置=r["指し先"]["位置"]) if r["指し先"] else None) for r in side],
                       問いの物で保留=len(a["指示の語"]["問いの物で保留"]))
    return dict(mind, 日=today, 経験=exp), rows


def run(days, parse, say=None, mind=None, mark=False, refer=False, note=False, link=False, time=False):
    """days = [1 日分の台本, ...]。→ {日ごと: [記録], 持ち越し}。"""
    mind, out = mind or new(), []
    for steps in days:
        mind, rows = day(mind, steps, parse, say, mark, refer, note, link, time)
        out.append(rows)
    return dict(版=[VERSION, F.VERSION9, E.VERSION], 日ごと=out, 持ち越し=mind)
