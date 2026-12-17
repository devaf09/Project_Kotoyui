"""習慣の候補と報告の場所の選び方が、別の章の経験で変わるかの上限診断（研究担当 #1443 の (h)、測る側の claude、1 回）。

  python tools/kotoyui_ask_habit_source_run.py --material 材料.json --out 出力.json

本体も恒久の記憶も変えない。乱数なし。波も閾値も使わない。回答は作らない・変えない（経験からの候補を別の欄に並べるだけ）。正解の採点はしない。
材料は外のファイルから渡す（道具の中に文を持たない）。形:
  {"経験章": {"行": [文, ...], "結末": {"報告通り": 文, "習慣通り": 文}},
   "評価章": {"行": [文, ...], "問い": 文, "直接確認": 文}}
使う部品（既存のまま。専用の読み取りは足さない）:
  586 節の道具 kotoyui_ask_habit_note_run.one : 章の行から 習慣の候補（控えを使う列）と 明示の場所 を別の欄に出す。
  読み i49_ledger_entry.read                 : 結末の文・直接確認の文の 物 と 先。章の行と同じ読みに通す。
  出どころの経験 i49zzzzz_source_exp          : new・note・settle・lean・count。
繋ぎ（欄の詰め替え 2 つ。新しい判断は入れない）:
  hold_answer   : 2 つの欄を「割れた保留」の形に詰める。出どころの名は欄の名（習慣の行／明示の行）。
  settle_answer : 結末（または直接確認）の読みの 先 を「回答」の形に詰める。
人が渡している物（上限診断と呼ぶ理由。全部「手渡し」に出す）:
  どの文が結末か・どの文が直接確認か（材料の欄で人が指す）。出どころの名 2 つ。章の品 = 評価章は問い、経験章は結末の文から取る。
  settle が求める「思考の波の読み」の札は形を合わせる為だけに付ける。道具が自分で読んだ答えではなく、人が指した文の読み。
腕（どれも同じ空の経験から始め、互いに独立）: 経験なし／報告通り／習慣通り。
見る所:
  経験の前後の内部値（未確認・経験・出どころごとの支持と反証）。
  評価章での両候補の出どころと、経験からの候補（直接確認の前）。
  直接確認の文を人が指して決着に使った後の、同じ評価章の読み（直接確認の後）。
  直接確認の文を、人が指さずに章の普通の行として足した時、どの欄に入るか。明示の場所に入るなら報告と区別できていない = 「未測定」。
取れなかった所は直さず「取得不能」に書き、その腕のその先は「未測定」とする。決着の場所が保留の候補のどれとも違う時（例えば指す語で書かれた場所）も決着に使わず、取得不能にする。指す語を前の場所へ繋ぐ処理は足さない。
限界: 読みの 物 は「〜の」で掛かる語を落とし、形容詞は残す。章によって品の名の残り方が違い得る。
既に決まっている分（部品の作りから出る。根拠に数えない）: 2 つの欄が取れれば、経験 1 件で lean は支持の在る側を出す。数えだけなので、直接確認も 1 件の支持・反証に成るだけ。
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

import kotoyui_ask_habit_note_run as HN  # noqa: E402

VERSION = "習慣と報告の選び方の上限診断 v1"  # v1: 流す前の直し 2 つ。章の品の控えの句は読みの主な述語と同じ原形の述語から取る。決着の場所が保留の候補のどれとも違えば決着に使わない
ARMS = ("経験なし", "報告通り", "習慣通り")
SRC_HABIT, SRC_STATED = "習慣の行", "明示の行"
UNMEASURED = "未測定"
HANDED = ("どの文が結末か", "どの文が直接確認か", "出どころの名（習慣の行／明示の行）", "章の品の取り方（評価章は問い、経験章は結末の文）", "決着の札（形を合わせるだけ）")
KEEP = ("物", "先", "元", "実行", "主な述語")


def hold_answer(res, tick):
    """586 節の 1 例の結果 → 割れた保留の形。同じ場所なら出どころを並べる。"""
    by = {}
    for p in HN.places(res, HN.COLS[0]):
        by.setdefault(p, []).append(SRC_HABIT)
    for p in sorted({s["場所"] for s in res["明示の場所"]}):
        by.setdefault(p, []).append(SRC_STATED)
    import i49zzzzz_situation_front as F
    return dict(回答=F.S.HOLD, 回答の出所=None, 根拠=[], 保留の理由=F.SPLIT_WHY, 保留の内訳=[dict(場所=p, 出どころ=s) for p, s in by.items()],
                物の場所=dict(問いの物=[res["問いの品の読みの物"]]), 刻み=tick)


def settle_answer(item, place, tick, row):
    import i49zzzzz_situation_front as F
    return dict(回答=place, 回答の出所=F.FROM_THINK, 根拠=[dict(行=row)], 保留の理由=None, 保留の内訳=[], 物の場所=dict(問いの物=[item]), 刻み=tick)


def sources(hold):
    return sorted({s for c in hold["保留の内訳"] for s in c["出どころ"]})


def missing(res, hold):
    """割れを作れない理由（無ければ空）。"""
    out = list(res["取得失敗"])
    got = sources(hold)
    if SRC_HABIT not in got:
        out.append("習慣の候補が取れない")
    if SRC_STATED not in got:
        out.append("明示の場所が取れない")
    if len(hold["保留の内訳"]) < 2:
        out.append("2 つの場所に割れない")
    return out


def close(read, item, hold):
    """結末・直接確認の読み → (場所, 取れない理由)。場所が保留の候補のどれとも違う時は決着に使わない（読めなかった事を経験にしない）。"""
    if read.get("先") in (None, ""):
        return None, "場所が読めない"
    if read.get("物") != item:
        return None, "品が章の品と合わない"
    if read["先"] not in [c["場所"] for c in hold["保留の内訳"]]:
        return None, "場所が候補と合わない（読めた先: %s）" % read["先"]
    return read["先"], None


def main_phrase(note, main):
    """章の品の控えの句 = 読みの主な述語と同じ原形の述語に、obj（無ければ nsubj）で付いた名詞の句。述語が 1 つの文では 586 節の取り方と同じ。"""
    return HN.item_phrase(dict(述語=[v for v in note["述語"] if v["原形"] == main]))


def counts(exp):
    import i49zzzzz_source_exp as SE
    return {s: SE.count(exp, s) for s in (SRC_HABIT, SRC_STATED)}


def arm(name, exp_res, endings, ev_res, confirm):
    """exp_res・ev_res = 586 節の 1 例の結果（経験章・評価章）。endings = {腕: 結末の読み}。confirm = 直接確認の読み。"""
    import i49zzzzz_source_exp as SE
    exp, out = SE.new(), dict(腕=name, 取得不能=[], 経験の前=dict(未確認=0, 経験=0))
    if name != ARMS[0]:
        hold = hold_answer(exp_res, 1)
        lack = missing(exp_res, hold)
        place, why = close(endings[name], exp_res["問いの品の読みの物"], hold)
        if why:
            lack.append("結末: " + why)
        out["経験章の保留"], out["結末の場所"] = hold["保留の内訳"], place
        if lack:
            out["取得不能"] += ["経験章: " + x for x in lack]
            out["評価"] = out["直接確認の後"] = UNMEASURED
            return out
        exp = SE.settle(SE.note(exp, hold), settle_answer(exp_res["問いの品の読みの物"], place, 2, "結末"))
    out["経験の後"] = dict(未確認=len(exp["未確認"]), 経験=exp["経験"], 数え=counts(exp))
    hold = hold_answer(ev_res, 3)
    lack = missing(ev_res, hold)
    out["評価章の保留"] = hold["保留の内訳"]
    if lack:
        out["取得不能"] += ["評価章: " + x for x in lack]
        out["評価"] = out["直接確認の後"] = UNMEASURED
        return out
    out["評価"] = SE.lean(exp, hold)
    place, why = close(confirm, ev_res["問いの品の読みの物"], hold)
    out["直接確認の場所"] = place
    if why:
        out["取得不能"].append("直接確認: " + why)
        out["直接確認の後"] = UNMEASURED
        return out
    exp2 = SE.settle(SE.note(exp, hold), settle_answer(ev_res["問いの品の読みの物"], place, 4, "直接確認"))
    out["直接確認の後"] = dict(数え=counts(exp2), 評価=SE.lean(exp2, hold))
    return out


def landed(mixed, row):
    """直接確認の文を普通の行として足した時、その行がどの欄に入ったか。"""
    cols = []
    if any(s["行"] == row for s in mixed["明示の場所"]):
        cols.append("明示の場所")
    if any(h["行"] == row for h in mixed["習慣の行"]):
        cols.append("習慣の行")
    return dict(入った欄=cols, 報告と区別=UNMEASURED if "明示の場所" in cols else "欄に入らない（区別も読みも出来ていない）" if not cols else "明示の欄には入らない")


def chapter(parse, rows, item_text):
    import i49_ledger_entry as LE
    import i49zzzzz_event_note as EN
    notes = [EN.note(i + 1, x, parse) for i, x in enumerate(rows)]
    reads = [{k: LE.read(parse(x)).get(k) for k in KEEP} for x in rows]
    iread = LE.read(parse(item_text))
    res = HN.one(notes, reads, main_phrase(EN.note(0, item_text, parse), iread.get("主な述語")), iread.get("物"))
    return dict(res, 控え=notes, 読み=reads)


def run(parse, material):
    import i49_ledger_entry as LE
    ex, ev = material["経験章"], material["評価章"]
    endings = {k: {f: LE.read(parse(v)).get(f) for f in KEEP} for k, v in ex["結末"].items()}
    confirm = {f: LE.read(parse(ev["直接確認"])).get(f) for f in KEEP}
    ex_res = {k: chapter(parse, list(ex["行"]), v) for k, v in ex["結末"].items()}
    ev_res = chapter(parse, list(ev["行"]), ev["問い"])
    mixed = chapter(parse, list(ev["行"]) + [ev["直接確認"]], ev["問い"])
    arms = {a: arm(a, ex_res.get(a), endings, ev_res, confirm) for a in ARMS}
    pick = lambda v: v if v == UNMEASURED else v["経験からの候補"]  # noqa: E731
    after = lambda v: v if v == UNMEASURED else v["評価"]["経験からの候補"]  # noqa: E731
    return dict(版=VERSION, 腕=list(ARMS), 手渡し=list(HANDED), 結末の読み=endings, 直接確認の読み=confirm, 経験章=ex_res, 評価章=ev_res,
                直接確認を普通の行にした時=dict(landed(mixed, len(ev["行"]) + 1), 候補=HN.places(mixed, HN.COLS[0]), 明示の場所=mixed["明示の場所"], 読み=mixed["読み"][-1], 控え=mixed["控え"][-1]),
                結果=arms, 数え=dict(経験からの候補={a: pick(r["評価"]) for a, r in arms.items()}, 直接確認の後の候補={a: after(r["直接確認の後"]) for a, r in arms.items()},
                               取得不能={a: r["取得不能"] for a, r in arms.items()}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--material", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    with open(a.material, encoding="utf-8") as f:
        material = json.load(f)
    res = run(KP.make(), material)
    res["材料の sha256"] = hashlib.sha256(open(a.material, "rb").read()).hexdigest()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write((json.dumps(dict(数え=res["数え"], 結末の読み=res["結末の読み"], 直接確認の読み=res["直接確認の読み"], 直接確認を普通の行にした時=res["直接確認を普通の行にした時"]), ensure_ascii=False, default=str) + "\n").encode("utf-8"))
    for n, r in res["結果"].items():
        o.write((json.dumps(r, ensure_ascii=False, default=str) + "\n").encode("utf-8"))
    for n, c in (("評価章", res["評価章"]),) + tuple(("経験章・" + k, v) for k, v in res["経験章"].items()):
        o.write((json.dumps(dict(章=n, 問いの品の控えの句=c["問いの品の控えの句"], 問いの品の読みの物=c["問いの品の読みの物"], 習慣の行=c["習慣の行"], 候補=c["候補"], 明示の場所=c["明示の場所"], 取得失敗=c["取得失敗"], 読み=c["読み"]), ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
