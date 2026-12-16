"""答えに必要な点だけ聞き、返事でどう変わるかを、既存の部品で診断する（研究担当 #1350、測る側の claude、1 回）。

  python tools/kotoyui_ask_reply_recheck_run.py --out 出力.json

本体は変えない。新しい判断の決めも足さない。541 節の材料の N1a・N1b・N3・N4 をそのまま使う。3 つの段を混ぜずに並べる:
  段 1（自力）: 初回の答えと印から、既存の聞き返しの候補（表から引く口の「開いた」）へ何が渡るか。
              照らしの出力に在る「記録に欠け」の点（聞く材料）も並べる。これは材料で、どの口にも繋がっていない。
  段 2（問いだけ人が補う）: 人が「籠に入れたのは朝ですか？」を N1b と N3 にだけ置く。返事 4 つを既存の部品に通す:
              記録の読み、時の欄、宛先の板（候補の名は 籠・鉢 と 籠だけ の 2 通り、決め手が無い時は 保留 と 新しい方 の 2 通り）。更新はしない。
  段 3（人が意味まで補う）: 返事の意味を人が置く（朝 = S-1 の時刻の補い、夕方 = S-1 の時刻は夕方、覚えてない・別の件 = 何も足さない）。
              補いは表に入れず、照らしに渡す行の写しにだけ足す（出所 = 返事）。同じ問いを問い直し、答え・点・印（541 節の新の決め）・裏付けの行を比べる。
N1a・N4 は追加の確認が要らない対照。期待は採点だけに使う。乱数なし。
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49zzzzz_writer_reference as WR  # noqa: E402
import kotoyui_ask_answer_check3_run as AC3  # noqa: E402
import kotoyui_ask_answer_check_run as AC  # noqa: E402
import kotoyui_ask_diff_points_run as D  # noqa: E402
import kotoyui_ask_exist_route_run as XR  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "必要な点だけ聞いて問い直す診断 v0"
ME, YOU = "私", "相手"
ASK = "籠に入れたのは朝ですか？"
ASKED = ("N1b", "N3")                       # 人が問いを置く 2 つ
CONTROL = ("N1a", "N4")                     # 追加の確認が要らない対照
USE = ASKED[:1] + CONTROL[:1] + ASKED[1:] + CONTROL[1:]
TARGET = "S-1"                              # 問いが指す行（人が置く）
REPLIES = {"朝": "うん、朝だよ", "夕方": "夕方だったよ", "覚えてない": "覚えてない", "別の件": "鉢の方は朝だよ"}
# 人が置く返事の意味: S-1 の時刻に足す語（None = 何も足さない）と、問い直しの期待
MEANING = {"朝": ("朝", "有"), "夕方": ("夕方", "不明"), "覚えてない": (None, "不明"), "別の件": (None, "不明")}
RIGHT_DST = {"朝": "籠", "夕方": "籠", "覚えてない": "籠", "別の件": None}      # 返事を結んでよい開いた問い（別の件は結ばないのが正しい）
CANDS = {"候補 籠・鉢": ["籠", "鉢"], "候補 籠だけ": ["籠"]}
TIES = ("保留", "新しい方")
RULE = "新"


def items():
    return {n.split()[0]: it for it in AC3.new_items() for n in [it["名"]] if n.split()[0] in USE}


def gaps(x):
    """照らした行の中の「記録に欠け」の点（聞く材料）。"""
    return [[c["行"], p] for c in x["後"]["照らした行"] for p, v in c["点"].items() if v == "記録に欠け"]


def stage1(parse, it):
    v = AC3.one(parse, it)
    L, rows = T.build(parse, it["場面の文"], True)
    thing, dst, day = it["値"]
    both = XR.both(L, rows, dict(欄="有無", 値=dict(物=thing, 先=dst, 日=day)))
    opened = both["表から引く口"].get("開いた行")
    out = dict(要求=v["要求"], 行=v["行"], 甲段の段=v.get("甲段の段"), 期待=it["期待"], 聞き返しの候補へ渡った物=opened or [], 口={})
    for m, x in v["口"].items():
        mk = x["後"]["決めごと"][RULE]
        out["口"][m] = dict(答え=x["答え"], 側=x["側"], 根拠の行=x["根拠の行"], 期待と側が合う=x["期待と側が合う"], 印=mk["印"], 裏付けに数えた行=mk["裏付けに数えた行"],
                           点=[[c["行"], c["点"]] for c in x["後"]["照らした行"]], 聞く材料=gaps(x),
                           繋がっていない案=dict(欠けの行が在れば聞く=bool(gaps(x)), 印Aの時だけ聞く="A" in mk["印"]))
    return out, v


def board(reply, cands, tie):
    row = dict(発話=[(ME, ASK, []), (YOU, reply, [])], 候補=list(cands))
    b = R.safe(lambda: WR.board_run(row, use_q=True, tie=tie))
    return dict(対象=b.get("対象"), 絞り=b.get("絞り"), 残り=[q["候補"] for q in b.get("残り") or []], 止まった=b.get("止まった"))


def stage2(parse, key):
    reply = REPLIES[key]
    toks = parse(reply)
    rd = R.safe(lambda: LE.read(toks, True))
    tp = R.safe(lambda: D.time_points(toks))
    out = dict(返事=reply, 解析=[list(t) for t in toks],
               記録の読み={k: rd.get(k) for k in ("主な述語", "実行", "物", "先", "日", "否定", "止まった")},
               時の欄=dict(時の句=tp.get("時の句"), 時刻の語=tp.get("時刻の語"), 止まった=tp.get("止まった")), 宛先の板={})
    for cn, cands in CANDS.items():
        for tie in TIES:
            b = board(reply, cands, tie)
            ok = b["対象"] == RIGHT_DST[key] if RIGHT_DST[key] else b["対象"] != "籠"
            out["宛先の板"]["%s・%s" % (cn, tie)] = dict(b, 籠の問いへ結ぶ=b["対象"] == "籠", 人の期待と合う=ok)
    out["返事だけで時刻の値が取れた"] = bool(tp.get("時刻の語"))
    return out


def recheck(v, key):
    """段 3: 行の写しにだけ補いを足して、照らし直す。表と口は触らない。"""
    word, want = MEANING[key]
    facts = {f["行"]: copy.deepcopy(f) for f in v["行"]}
    before = copy.deepcopy(facts)
    if word is not None:
        facts[TARGET]["時刻"] = [word]
        facts[TARGET]["時刻の出所"] = "返事（人が意味を置いた別枠）"
    pending = [rid for rid, f in facts.items() if f["結果"] != "記録"]
    req = v["要求"]
    out = dict(足した語=word, 問い直しの期待=want, 変わった行=sorted(k for k in facts if facts[k] != before[k]), 口={})
    for m, x in v["口"].items():
        ev = x["根拠の行"]
        ids = ev + [i for i in pending if i not in ev]
        chk = [AC.check(req, facts[i]) for i in ids]
        mk = AC3.marks(req, x["側"], chk, RULE)
        old = x["後"]["決めごと"][RULE]
        t = next((c["点"]["時刻"] for c in chk if c["行"] == TARGET), None)
        out["口"][m] = dict(答え_前=x["答え"], 答え_後=x["答え"], 答えが変わった=False, 側=x["側"], S1の時刻の点=t,
                           印_前=old["印"], 印_後=mk["印"], 裏付けの行_前=old["裏付けに数えた行"], 裏付けの行_後=mk["裏付けに数えた行"],
                           根拠か印が変わった=old != mk, 期待と側が合う=x["側"] == AC.SIDE[want],
                           誤った更新=bool(word is None and old != mk))
    return out


def run(parse):
    its = items()
    res = dict(版=VERSION, 問い=ASK, 問いを置く=list(ASKED), 対照=list(CONTROL), 解析=dict(問い=[list(t) for t in parse(ASK)]), 段1={}, 段2={}, 段3={}, 数え={})
    kept = {}
    for n in USE:
        got = R.safe(lambda n=n: stage1(parse, its[n]))
        if isinstance(got, tuple):
            res["段1"][n], kept[n] = got
        else:
            res["段1"][n] = got
    for key in REPLIES:
        res["段2"][key] = R.safe(lambda key=key: stage2(parse, key))
    for n in ASKED:
        res["段3"][n] = {key: R.safe(lambda key=key: recheck(kept[n], key)) for key in REPLIES} if n in kept else dict(止まった="段 1 で止まった")
    s1 = [x for v in res["段1"].values() for x in v.get("口", {}).values()]
    s3 = [x for v in res["段3"].values() for r in v.values() if isinstance(r, dict) for x in r.get("口", {}).values()]
    res["断り"] = "段 3 の答えは口を呼び直していない。補いを表に入れないので、口に渡る物が変わらず、答えは作りから同じ。比べたのは点・印・裏付けの行だけ。"
    res["数え"] = dict(
        段1_聞き返しの候補へ渡った件数=sum(len(v.get("聞き返しの候補へ渡った物") or []) for v in res["段1"].values()),
        段1_案_欠けの行が在れば聞く={n: any(x["繋がっていない案"]["欠けの行が在れば聞く"] for x in v.get("口", {}).values()) for n, v in res["段1"].items()},
        段1_案_印Aの時だけ聞く={n: any(x["繋がっていない案"]["印Aの時だけ聞く"] for x in v.get("口", {}).values()) for n, v in res["段1"].items()},
        段1_口の数=len(s1),
        段2_時刻の値が取れた返事=[k for k, v in res["段2"].items() if v.get("返事だけで時刻の値が取れた")],
        段2_板が人の期待と合わない=[[k, c] for k, v in res["段2"].items() for c, b in (v.get("宛先の板") or {}).items() if not b["人の期待と合う"]],
        段3_口の数=len(s3), 段3_答えが変わった=sum(x["答えが変わった"] for x in s3), 段3_根拠か印が変わった=sum(x["根拠か印が変わった"] for x in s3),
        段3_誤った更新=sum(x["誤った更新"] for x in s3), 段3_期待と側が合う=sum(x["期待と側が合う"] for x in s3))
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for n, v in res["段1"].items():
        out.append(dict(段1=n, **{k: v.get(k) for k in ("期待", "要求", "行", "甲段の段", "聞き返しの候補へ渡った物", "止まった")}))
        for m, x in v.get("口", {}).items():
            out.append(dict(段1=n, 口=m, **x))
    for k, v in res["段2"].items():
        out.append(dict(段2=k, **v))
    for n, v in res["段3"].items():
        for k, r in v.items():
            out.append(dict(段3=n, 返事=k, 内容=r))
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
